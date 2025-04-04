import os
import time
import logging
from logging.handlers import RotatingFileHandler

from flask import Flask
from app.data_ingestor import DataIngestor
from app.task_runner import ThreadPool

RESULTS_DIR = "results"
if not os.path.exists(RESULTS_DIR):
    os.makedirs(RESULTS_DIR)

webserver = Flask(__name__)

logger = logging.getLogger("webserver")
logger.setLevel(logging.INFO)

handler = RotatingFileHandler("webserver.log", maxBytes=100_000, backupCount=5)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
handler.setFormatter(formatter)
handler.setLevel(logging.INFO)
handler.converter = time.gmtime

logger.addHandler(handler)
webserver.logger = logger

csv_path = "./nutrition_activity_obesity_usa_subset.csv"
webserver.data_ingestor = DataIngestor(csv_path, logger)
webserver.data_ingestor.process_csv()

webserver.tasks_runner = ThreadPool(webserver.data_ingestor, logger)

webserver.job_counter = 1

from app import routes
