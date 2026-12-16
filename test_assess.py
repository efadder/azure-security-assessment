import unittest
from assess import assess


class EvidenceTests(unittest.TestCase):
    def test_missing_and_wrong_types(self):
        for value in [None, 1, "true"]:
            self.assertEqual(list(assess([dict(name="a", kind="web", https=value)]))[0]["status"], "UNKNOWN")

    def test_transport_and_blob(self):
        row = dict(name="b", kind="storage", https=True, tls="TLS1_0", blob=False)
        self.assertEqual([r["status"] for r in assess([row])], ["PASS", "REVIEW", "PASS"])

    def test_empty_scope(self):
        with self.assertRaises(ValueError):
            list(assess([]))
