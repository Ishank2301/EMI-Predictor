import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from hosted import main


class TestCalculator(unittest.TestCase):
    data = dict(amount=120000, months=12, rate=0, budget=0)
    client = TestClient(main.app)

    def test_unavailable(self):
        with patch.object(main, "count_run", side_effect=main.psycopg.OperationalError("private")):
            response = self.client.post("/api/calculate", json=self.data)
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.headers["Retry-After"], "5")
            self.assertNotIn("private", response.text)

    def test_response(self):
        with patch.object(main, "count_run", return_value=3) as counter:
            invalid = dict(self.data, months=0)
            self.assertEqual(self.client.post("/api/calculate", json=invalid).status_code, 422)
            counter.assert_not_called()
            r = self.client.post("/api/calculate", json=self.data)
            self.assertEqual(r.status_code, 200)
            counter.assert_called_once()
            rows = dict(r.json()["rows"])
            self.assertEqual(rows["Monthly payment"], "₹10,000.00")
            self.assertEqual(rows["Monthly budget less payment"], "₹-10,000.00")
            self.assertEqual(rows["Principal at your budget"], "₹0.00")
