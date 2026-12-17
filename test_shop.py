import unittest
from shop import recommend, total


class ShopTests(unittest.TestCase):
    def test_discount(self):
        self.assertEqual(total([0, 1]), 60)

    def test_exact_budget(self):
        self.assertEqual(recommend("", "", 20)[0]["id"], 0)

    def test_empty(self):
        self.assertEqual(recommend("", "", 19), [])

    def test_cart(self):
        picks = recommend("", "", 45, cart=[0])
        self.assertTrue(picks)
        for p in picks:
            self.assertLessEqual(p["cost"], 25)
            self.assertNotEqual(p["id"], 0)

    def test_filters(self):
        picks = recommend("", "", 120, category="Tops", deals=True)
        self.assertTrue(picks)
        for p in picks:
            self.assertEqual(p["category"], "Tops")
            self.assertGreater(int(p["sale"]), 0)

    def test_feedback(self):
        for signal in [{"likes": [9]}, {"views": [9]}]:
            self.assertEqual(recommend("", "", 100, **signal)[0]["id"], 9)

    def test_preference(self):
        self.assertEqual(recommend("Minimal", "Black", 120)[0]["style"], "Minimal")
