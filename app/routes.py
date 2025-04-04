"""
Module containing Flask route definitions for API endpoints
handling asynchronous job execution and result retrieval.
"""

from flask import request, jsonify
from app import webserver
from app import utils as ut


@webserver.route('/api/post_endpoint', methods=['POST'])
def post_endpoint():
    """Example POST endpoint that echoes received JSON data."""
    if request.method == 'POST':
        data = request.json
        print(f"got data in post {data}")
        return jsonify({"message": "Received data successfully", "data": data})
    return jsonify({"error": "Method not allowed"}), 405


@webserver.route('/api/get_results/<job_id>', methods=['GET'])
def get_response(job_id):
    """Return job result if available, otherwise return job status."""
    job_id = int(job_id)
    print(f"JobID is {job_id}")

    if job_id not in webserver.tasks_runner.tasks_status:
        return jsonify({"error": "Invalid job ID"})

    status = webserver.tasks_runner.tasks_status[job_id]
    if status == "running":
        return jsonify({"status": "running"})

    result = ut.extract_result(job_id)

    if status == "shutdown":
        return jsonify(result)

    return jsonify({"status": "done", "data": result})


def _submit_job(data, job_type):
    """Helper to register a job and return the job_id."""
    data['type'] = job_type
    job_id = webserver.tasks_runner.register_job(data)
    return jsonify({"job_id": job_id})


@webserver.route('/api/states_mean', methods=['POST'])
def states_mean_request():
    """Submit a job to compute mean per state."""
    data = request.json
    return _submit_job(data, ut.JobType.STATES_MEAN)


@webserver.route('/api/state_mean', methods=['POST'])
def state_mean_request():
    """Submit a job to compute mean for a specific state."""
    data = request.json
    return _submit_job(data, ut.JobType.STATE_MEAN)


@webserver.route('/api/best5', methods=['POST'])
def best5_request():
    """Submit a job to compute the top 5 best-performing states."""
    data = request.json
    return _submit_job(data, ut.JobType.BEST5)


@webserver.route('/api/worst5', methods=['POST'])
def worst5_request():
    """Submit a job to compute the bottom 5 worst-performing states."""
    data = request.json
    return _submit_job(data, ut.JobType.WORST5)


@webserver.route('/api/global_mean', methods=['POST'])
def global_mean_request():
    """Submit a job to compute the global mean."""
    data = request.json
    return _submit_job(data, ut.JobType.GLOBAL_MEAN)


@webserver.route('/api/diff_from_mean', methods=['POST'])
def diff_from_mean_request():
    """Submit a job to compute difference from global mean for all states."""
    data = request.json
    return _submit_job(data, ut.JobType.DIFF_FROM_MEAN)


@webserver.route('/api/state_diff_from_mean', methods=['POST'])
def state_diff_from_mean_request():
    """Submit a job to compute difference from global mean for a specific state."""
    data = request.json
    return _submit_job(data, ut.JobType.STATE_DIFF_FROM_MEAN)


@webserver.route('/api/mean_by_category', methods=['POST'])
def mean_by_category_request():
    """Submit a job to compute mean by stratification category."""
    data = request.json
    return _submit_job(data, ut.JobType.MEAN_BY_CATEGORY)


@webserver.route('/api/state_mean_by_category', methods=['POST'])
def state_mean_by_category_request():
    """Submit a job to compute mean by category for a specific state."""
    data = request.json
    return _submit_job(data, ut.JobType.STATE_MEAN_BY_CATEGORY)


@webserver.route('/api/graceful_shutdown', methods=['GET'])
def graceful_shutdown_request():
    """Trigger a graceful shutdown of the thread pool."""
    webserver.tasks_runner.graceful_shutdown()
    return jsonify({"status": "shutdown"})


@webserver.route('/api/jobs', methods=['GET'])
def jobs_request():
    """Return a list of all jobs and their statuses."""
    jobs = [
        {f"job_id_{job_id}": status}
        for job_id, status in webserver.tasks_runner.tasks_status.items()
    ]
    return jsonify(jobs)


@webserver.route('/api/num_jobs', methods=['GET'])
def num_jobs_request():
    """Return the number of currently running jobs."""
    running = sum(1 for status in webserver.tasks_runner.tasks_status.values()
                if status == "running")
    return jsonify({"num_jobs": running})


@webserver.route('/')
@webserver.route('/index')
def index():
    """Homepage listing all available routes."""
    msg = "Hello, World!\nInteract with the webserver using one of the defined routes:\n"
    routes = get_defined_routes()
    for route in routes:
        msg += f"<p>{route}</p>"
    return msg


def get_defined_routes():
    """Return a list of all defined URL routes with methods."""
    route_list = []
    for rule in webserver.url_map.iter_rules():
        methods = ', '.join(rule.methods)
        route_list.append(f"Endpoint: \"{rule}\" Methods: \"{methods}\"")
    return route_list
