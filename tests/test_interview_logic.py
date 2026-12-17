import unittest

from interview_logic import build_interview_instructions


class InterviewInstructionsTests(unittest.TestCase):
    def test_instructions_use_the_three_generated_questions_in_order(self):
        questions = [
            "How would you design a reliable API?",
            "What did you build for your capstone project?",
            "How did you test your data pipeline?",
        ]

        instructions = build_interview_instructions("Avery", "Backend Engineer", questions)

        positions = [instructions.index(question) for question in questions]
        self.assertEqual(positions, sorted(positions))
        self.assertTrue(all(instructions.count(question) == 1 for question in questions))
        self.assertNotIn("bachelor's", instructions)
        self.assertNotIn("three projects", instructions)

    def test_instructions_reject_an_empty_question_list(self):
        with self.assertRaises(ValueError):
            build_interview_instructions("Avery", "Backend Engineer", [])


if __name__ == "__main__":
    unittest.main()