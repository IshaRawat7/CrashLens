import unittest
from engine.log_parser import parse_logs
from engine.incident_grouper import group_incidents

class EngineTests(unittest.TestCase):
    def test_parser_extracts_levels(self):
        df = parse_logs("2026-12-15 10:00:00 ERROR [api] request failed")
        self.assertEqual(df.iloc[0]["level"], "ERROR")
        self.assertEqual(df.iloc[0]["service"], "api")
    def test_repeated_errors_group(self):
        raw = "\n".join([
            "2026-12-15 10:00:00 ERROR [db] connection timeout 10",
            "2026-12-15 10:01:00 ERROR [db] connection timeout 20",
            "2026-12-15 10:02:00 ERROR [db] connection timeout 30",
        ])
        result = group_incidents(parse_logs(raw))
        self.assertEqual(int(result.iloc[0]["count"]), 3)

if __name__ == "__main__":
    unittest.main()
