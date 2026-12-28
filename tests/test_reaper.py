import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "tools"))
from reaper import decide

NOW = datetime(2026, 12, 26, 18, 0, 0, tzinfo=timezone.utc)


def decision(managed_by=None, **tags):
    tags = {key.replace("_", "-"): value for key, value in tags.items()}
    return decide({"name": "rg", "tags": tags, "managedBy": managed_by}, NOW)[0]


class Decide(unittest.TestCase):
    def test_other_projects_are_never_touched(self):
        self.assertEqual(decide({"name": "rg-tfstate", "tags": None}, NOW)[0], "ignore")
        self.assertEqual(decision(project="az104-labs", expires_at="2020-01-01T00:00:00Z"), "ignore")

    def test_aks_node_group_is_left_to_aks(self):
        self.assertEqual(decision("/some/cluster", project="proven-failover", expires_at="2020-01-01T00:00:00Z"), "ignore")

    def test_expired_is_deleted(self):
        self.assertEqual(decision(project="proven-failover", expires_at="2026-12-26T17:59:59Z"), "delete")
        self.assertEqual(decision(project="proven-failover", expires_at="2026-12-26T18:00:00Z"), "delete")

    def test_running_session_is_kept(self):
        self.assertEqual(decision(project="proven-failover", expires_at="2026-12-26T18:00:01Z"), "keep")

    def test_permanent_is_kept(self):
        self.assertEqual(decision(project="proven-failover", lifetime="permanent"), "keep")

    def test_mistakes_are_reported_and_never_deleted(self):
        self.assertEqual(decision(project="proven-failover"), "problem")
        self.assertEqual(decision(project="proven-failover", expires_at="tomorrow"), "problem")
        self.assertEqual(decision(project="proven-failover", expires_at="2027-12-26T18:00:00Z"), "problem")


if __name__ == "__main__":
    unittest.main()
