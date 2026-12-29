import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient

import server
from cascade_cli import CascadeResult, StockCandidate


class TestCascadeApi(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(server.app, raise_server_exceptions=False)

    def test_cascade_endpoint_returns_normalized_tiers(self):
        dummy_result = CascadeResult(
            theme="防衛ドローン",
            source="mock",
            upstream=[
                StockCandidate(
                    ticker="6758",
                    name="ソニーG",
                    market="JP",
                    role="センサー",
                    reason="モック検証用",
                )
            ],
            tier1=[],
            tier2=[],
            tier3_unexpected=[],
        )
        with patch("server.run_cascade", return_value=dummy_result):
            res = self.client.post(
                "/api/cascade",
                json={"theme": "防衛ドローン", "model": "gemini-flash-lite-latest"},
            )

        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["theme"], "防衛ドローン")
        self.assertEqual(len(body["upstream"]), 1)
        self.assertEqual(body["upstream"][0]["ticker"], "6758")



    def test_cascade_endpoint_rejects_empty_theme(self):
        res = self.client.post(
            "/api/cascade",
            json={"theme": "", "model": "gemini-flash-lite-latest"},
        )
        self.assertEqual(res.status_code, 422)

    def test_cascade_endpoint_handles_upstream_exception(self):
        with patch("server.run_cascade", side_effect=RuntimeError("API failure")):
            res = self.client.post(
                "/api/cascade",
                json={"theme": "??????", "model": "gemini-flash-lite-latest"},
            )
        self.assertGreaterEqual(res.status_code, 500)



    def test_cascade_endpoint_rejects_blank_theme(self):
        res = self.client.post(
            "/api/cascade",
            json={"theme": "   ", "model": "gemini-flash-lite-latest"},
        )
        self.assertEqual(res.status_code, 422)


if __name__ == "__main__":
    unittest.main()
