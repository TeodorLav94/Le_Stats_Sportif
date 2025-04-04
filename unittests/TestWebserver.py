import unittest
from app import webserver
from app import utils as ut

class TestWebserver(unittest.TestCase):
    """Unit tests for the webserver Flask app routes."""

    @classmethod
    def setUpClass(cls):
        # Asigură că datele sunt procesate înainte de orice test
        if not webserver.data_ingestor.data:
            webserver.data_ingestor.process_csv()

    def setUp(self):
        self.client = webserver.test_client()

    def test_index_route(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Interact with the webserver", response.data)

    def test_states_mean(self):
        data = {"question": "Percent of adults aged 18 years and older who have obesity"}
        response = self.client.post('/api/states_mean', json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_state_mean(self):
        data = {
            "question": "Percent of adults aged 18 years and older who have obesity",
            "state": "California"
        }
        response = self.client.post('/api/state_mean', json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_best5(self):
        data = {"question": "Percent of adults aged 18 years and older who have obesity"}
        response = self.client.post('/api/best5', json=data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("job_id", response.get_json())

    def test_jobs_status(self):
        response = self.client.get('/api/jobs')
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.get_json(), list)

    def test_num_jobs(self):
        response = self.client.get('/api/num_jobs')
        self.assertEqual(response.status_code, 200)
        self.assertIn("num_jobs", response.get_json())

    def test_graceful_shutdown(self):
        response = self.client.get('/api/graceful_shutdown')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "shutdown")


if __name__ == '__main__':
    unittest.main()
