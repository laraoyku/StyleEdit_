import tempfile
import unittest
from pathlib import Path
from datetime import date
from fastapi import HTTPException
import app


class ShoppingTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(setattr, app, "database", app.database)
        app.database = Path(folder.name) / "test.db"

    def test_ranking(self):
        app.preferences("Minimal", "Black", "", 120, False)
        first = app.recommendations()["items"][0]
        self.assertEqual(first["match"], 87)
        self.assertEqual(first["cost"], 20)

    def test_budget(self):
        app.preferences("", "", "", 20, False)
        app.change("add", 0)
        with self.assertRaises(HTTPException):
            app.change("add", 1)
        self.assertEqual(app.recommendations()["items"], [])

    def test_persistence(self):
        app.change("like", 3)
        app.change("view", 1)
        app.change("add", 0)
        app.change("schedule", day=date.today())
        state = app.load()
        self.assertEqual(state["likes"], [3])
        self.assertEqual(state["views"], [1])
        self.assertEqual(state["reminder"], date.today().isoformat())
        app.change("remove", 0)
        self.assertFalse(app.load()["reminder"])
