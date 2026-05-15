import unittest
from memory.database import MemoryManager
import os

class TestMemory(unittest.TestCase):
    def setUp(self):
        self.db_path = "memory/test_memory.db"
        self.memory = MemoryManager(db_path=self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_preferences(self):
        self.memory.set_preference("user_name", "Tony Stark")
        val = self.memory.get_preference("user_name")
        self.assertEqual(val, "Tony Stark")

    def test_conversations(self):
        self.memory.add_conversation("User", "Hello")
        history = self.memory.get_recent_conversations(limit=1)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0][1], "Hello")

if __name__ == "__main__":
    unittest.main()
