"""
Module responsible for managing thread pool and job execution using TaskRunner workers.
"""

import os
import logging
import statistics
from queue import Queue, Empty
from threading import Thread, Event, Lock

from app import utils as ut


class ThreadPool:
    """ThreadPool class to handle job execution using multiple threads."""

    def __init__(self, data_ingestor, logger):
        self.logger = logger
        self.data_ingestor = data_ingestor
        self.tasks_queue = Queue()
        self.shutdown_event = Event()
        self.status_lock = Lock()
        self.tasks_status = {}
        self.threads = []

        for _ in range(self._get_thread_count()):
            config = RunnerConfig(
                queue=self.tasks_queue,
                shutdown_event=self.shutdown_event,
                tasks_status=self.tasks_status,
                data_ingestor=self.data_ingestor,
                logger=self.logger
            )
            worker = TaskRunner(config)
            worker.start()
            self.threads.append(worker)

        self.logger.info("ThreadPool initialized with %d threads.", len(self.threads))

    def _get_thread_count(self):
        """Return number of threads to use based on environment or CPU count."""
        return int(os.getenv("TP_NUM_OF_THREADS", os.cpu_count()))

    def register_job(self, job_data):
        """Register a job and assign a unique job_id to it."""
        with self.status_lock:
            job_id = len(self.tasks_status) + 1

        job_data['job_id'] = job_id

        if self.shutdown_event.is_set():
            self.tasks_status[job_id] = "shutdown"
            ut.write_result(job_id, {"job_id": -1, "status": "shutdown"})
            return job_id

        self.tasks_status[job_id] = "running"
        self.tasks_queue.put(job_data)
        self.logger.info("Job %d added to queue.", job_id)

        return job_id

    def graceful_shutdown(self):
        """Signal shutdown and wait for threads to terminate."""
        self.logger.info("Shutting down thread pool...")
        self.shutdown_event.set()

        for thread in self.threads:
            thread.join()

        logging.shutdown()


class RunnerConfig:
    """Holds configuration for TaskRunner threads."""

    def __init__(self, queue, shutdown_event, tasks_status, data_ingestor, logger):
        self.queue = queue
        self.shutdown_event = shutdown_event
        self.tasks_status = tasks_status
        self.data_ingestor = data_ingestor
        self.logger = logger


class TaskRunner(Thread):
    """Worker thread that handles job execution."""

    def __init__(self, config):
        super().__init__()
        self.queue = config.queue
        self.shutdown_event = config.shutdown_event
        self.tasks_status = config.tasks_status
        self.data_ingestor = config.data_ingestor
        self.logger = config.logger

    def run(self):
        """Main execution loop for worker thread."""
        while not self.shutdown_event.is_set():
            try:
                task = self.queue.get(timeout=1)
                job_id = task["job_id"]
                result = self._handle_task(task)
                ut.write_result(job_id, result)
                self.tasks_status[job_id] = "done"
                self.logger.info("Job %d completed.", job_id)
            except Empty:
                continue

    def _handle_task(self, task):
        """Dispatch job execution based on task type."""
        q = task['question']
        job_type = task['type']
        self.logger.info("Processing job %d with question: %s", task['job_id'], q)

        dispatch = {
            ut.JobType.STATES_MEAN: lambda: self._states_mean(q),
            ut.JobType.STATE_MEAN: lambda: self._state_mean(q, task['state']),
            ut.JobType.BEST5: lambda: self._top5(q, best=True),
            ut.JobType.WORST5: lambda: self._top5(q, best=False),
            ut.JobType.GLOBAL_MEAN: lambda: self._global_mean(q),
            ut.JobType.DIFF_FROM_MEAN: lambda: self._diff_from_global_mean(q),
            ut.JobType.STATE_DIFF_FROM_MEAN: lambda: self._state_diff_from_mean(q, task['state']),
            ut.JobType.MEAN_BY_CATEGORY: lambda: self._mean_by_category(q),
            ut.JobType.STATE_MEAN_BY_CATEGORY: lambda: self._state_mean_by_category(q, task['state'])
        }

        return dispatch.get(job_type, lambda: {"error": "invalid type"})()

    def _states_mean(self, question):
        return {
            state: statistics.mean(values["Data_Value"])
            for state, values in self.data_ingestor.data[question].items()
        }

    def _state_mean(self, question, state):
        values = self.data_ingestor.data[question][state]["Data_Value"]
        return {state: statistics.mean(values)}

    def _top5(self, question, best=True):
        state_means = {
            state: statistics.mean(data["Data_Value"])
            for state, data in self.data_ingestor.data[question].items()
        }

        is_min_better = question in self.data_ingestor.questions_best_is_min
        sorted_items = sorted(
            state_means.items(),
            key=lambda item: item[1],
            reverse=not is_min_better if best else is_min_better
        )

        return dict(sorted_items[:5])

    def _global_mean(self, question):
        total = 0
        count = 0
        for state_data in self.data_ingestor.data[question].values():
            values = state_data["Data_Value"]
            total += sum(values)
            count += len(values)
        return {"global_mean": total / count}

    def _diff_from_global_mean(self, question):
        global_avg = self._global_mean(question)["global_mean"]
        return {
            state: global_avg - statistics.mean(data["Data_Value"])
            for state, data in self.data_ingestor.data[question].items()
        }

    def _state_diff_from_mean(self, question, state):
        global_avg = self._global_mean(question)["global_mean"]
        local_avg = statistics.mean(self.data_ingestor.data[question][state]["Data_Value"])
        return {state: global_avg - local_avg}

    def _mean_by_category(self, question):
        result = {}
        for state, state_data in self.data_ingestor.data[question].items():
            for key, values in state_data.items():
                if key not in ("Data_Value", "('', '')"):
                    label = key[0:1] + f"'{state}', " + key[1:]
                    result[label] = statistics.mean(values)
        return result

    def _state_mean_by_category(self, question, state):
        result = {}
        state_data = self.data_ingestor.data[question][state]
        for key, values in state_data.items():
            if key != "Data_Value":
                result[key] = statistics.mean(values)
        return {state: result}
