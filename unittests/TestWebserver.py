import unittest
from app import webserver
from app import utils as ut


class TestWebserver(unittest.TestCase):
    """Unit tests for the webserver Flask app routes."""

    @classmethod
    def setUpClass(cls):
        # Ensure CSV data is loaded before any test runs
        if not webserver.data_ingestor.data:
            webserver.data_ingestor.process_csv()

    @classmethod
    def tearDownClass(cls):
        # Gracefully shutdown background threads after tests complete
        webserver.tasks_runner.graceful_shutdown()

    def setUp(self):
        self.client = webserver.test_client()

    def test_states_mean(self):
        data = {"question": "Percent of adults aged 18 years and older who have obesity"}
        response = self.client.post("/api/states_mean", json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_state_mean(self):
        data = {
            "question": "Percent of adults aged 18 years and older who have obesity",
            "state": "California"
        }
        response = self.client.post("/api/state_mean", json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_best5(self):
        data = {"question": "Percent of adults aged 18 years and older who have obesity"}
        response = self.client.post("/api/best5", json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_worst5(self):
        data = {"question": "Percent of adults aged 18 years and older who have obesity"}
        response = self.client.post("/api/worst5", json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_global_mean(self):
        data = {"question": "Percent of adults aged 18 years and older who have obesity"}
        response = self.client.post("/api/global_mean", json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_diff_from_mean(self):
        data = {"question": "Percent of adults aged 18 years and older who have obesity"}
        response = self.client.post("/api/diff_from_mean", json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_state_diff_from_mean(self):
        data = {
            "question": "Percent of adults aged 18 years and older who have obesity",
            "state": "California"
        }
        response = self.client.post("/api/state_diff_from_mean", json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_mean_by_category(self):
        data = {"question": "Percent of adults aged 18 years and older who have obesity"}
        response = self.client.post("/api/mean_by_category", json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_state_mean_by_category(self):
        data = {
            "question": "Percent of adults aged 18 years and older who have obesity",
            "state": "California"
        }
        response = self.client.post("/api/state_mean_by_category", json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())


if __name__ == '__main__':
    unittest.main()
