import os
import tempfile
import unittest

class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["DATABASE_PATH"] = os.path.join(self.tmp.name, "test.sqlite3")
        from importlib import reload
        import bot.config, bot.db
        reload(bot.config)
        reload(bot.db)
        self.db = bot.db
        self.db.init_db()

    def tearDown(self):
        self.tmp.cleanup()

    def test_default_and_save(self):
        settings = self.db.get_settings(123)
        self.assertEqual(settings["name"], "সহকারী")
        settings["name"] = "মাস্টার জন"
        self.db.save_settings(123, settings)
        self.assertEqual(self.db.get_settings(123)["name"], "মাস্টার জন")

    def test_history(self):
        self.db.add_history(321, "user", "হ্যালো")
        self.assertEqual(self.db.get_history(321)[0]["content"], "হ্যালো")

if __name__ == "__main__":
    unittest.main()
