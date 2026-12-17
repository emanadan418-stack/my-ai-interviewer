import tempfile
import unittest
from pathlib import Path

from interview_store import get_transcript, save_transcript


class InterviewStoreTests(unittest.TestCase):
    def test_transcript_can_be_read_once_and_removed(self):
        transcript = "Interviewer: Welcome.\nCandidate: Thank you."
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "interviews.db"
            save_transcript("room-123", transcript, database_path)

            self.assertEqual(get_transcript("room-123", database_path), transcript)
            self.assertEqual(get_transcript("room-123", database_path, consume=True), transcript)
            self.assertIsNone(get_transcript("room-123", database_path))

    def test_unknown_room_has_no_transcript(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "interviews.db"
            self.assertIsNone(get_transcript("missing-room", database_path))


if __name__ == "__main__":
    unittest.main()