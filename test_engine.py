import unittest
from test_contract import example
from engine import evaluate


class Decisions(unittest.TestCase):

    def test_missing_asset(self):
        d = example()
        d["current"] = []
        self.assertEqual({r["status"] for r in evaluate(d)}, {"review"})

    def test_case_collision(self):
        d = example()
        d["current"].append(d["current"][0] | {"id": "SITE-CHECKOUT"})
        with self.assertRaises(ValueError):
            evaluate(d)

    def test_wrong_boolean_type(self):
        d = example()
        d["current"][0]["properties"]["httpsOnly"] = 1
        self.assertEqual(evaluate(d)[0]["metrics"]["current"], "unknown")

    def test_critical_inventory_uses_same_id_rules(self):
        d = example()
        d["previous"] = []
        d["critical"] = [" SITE-CHECKOUT "]
        d["owners"] = {"Site-Checkout": "Commerce"}
        row = evaluate(d)[0]
        self.assertEqual((row["status"], row["owner"]), ("hold", "Commerce"))

    def test_owner_collision(self):
        d = example()
        d["owners"]["SITE-CHECKOUT"] = "Different team"
        with self.assertRaises(ValueError):
            evaluate(d)

    def test_critical_resource_missing_from_both_exports(self):
        d = example()
        d["critical"].append("offline-site")
        row = evaluate(d)[0]
        self.assertEqual(row["subject"], "offline-site · inventory")
        self.assertEqual(row["status"], "review")

    def test_export_must_be_an_array(self):
        with self.assertRaises(ValueError):
            evaluate(example() | {"current": {}})

    def test_resource_type_cannot_change_silently(self):
        d = example()
        d["current"][0]["type"] = "microsoft.keyvault/vaults"
        with self.assertRaises(ValueError):
            evaluate(d)
