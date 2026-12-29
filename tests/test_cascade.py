import unittest
from cascade_cli import _normalize_cascade_payload, StockCandidate


class TestCascadeNormalize(unittest.TestCase):
    def test_dict_payload_maps_all_tiers(self):
        payload = {
            "upstream": [{"code": "6758", "company": "ソニーG", "market": "JP", "reason": "センサー"}],
            "tier1": [{"ticker": "7011", "name": "三菱重工", "market": "JP", "rationale": "防衛"}],
            "tier2": [],
            "tier3_unexpected": [],
        }
        norm = _normalize_cascade_payload(payload, "防衛ドローン")
        self.assertEqual(norm["theme"], "防衛ドローン")
        self.assertEqual(len(norm["upstream"]), 1)
        candidate = StockCandidate(**norm["upstream"][0])
        self.assertEqual(candidate.ticker, "6758")
        self.assertTrue(candidate.role)
        self.assertTrue(candidate.reason)

    def test_list_payload_fallback_to_tier_buckets(self):
        payload = [
            {"category": "tier1", "description": "一次サプライヤー候補"},
            {"category": "unknown", "description": "未知カテゴリは tier1 へ"},
        ]
        norm = _normalize_cascade_payload(payload, "深夜電力とEV")
        self.assertEqual(len(norm["tier1"]), 2)


if __name__ == "__main__":
    unittest.main()
