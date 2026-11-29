import unittest
from task_engine import Queue

class QueueTests(unittest.TestCase):
    def test_priority_and_completion(self):
        q = Queue(":memory:")
        q.submit("echo", {"x":1}, 0)
        high = q.submit("echo", {"x":2}, 10)
        self.assertTrue(q.run_once())
        self.assertEqual(q.db.execute("SELECT status FROM tasks WHERE id=?", (high,)).fetchone()[0], "succeeded")
    def test_unknown_handler(self):
        q = Queue(":memory:")
        ident = q.submit("send_email", {})
        q.run_once()
        self.assertEqual(q.db.execute("SELECT status FROM tasks WHERE id=?", (ident,)).fetchone()[0], "awaiting_approval")

if __name__ == "__main__":
    unittest.main()
