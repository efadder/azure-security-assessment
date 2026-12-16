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
