import unittest
from core import Chunk, parse_document, retrieve, extractive_answer, extractive_summary


class DocumentTests(unittest.TestCase):
    def setUp(self):
        self.chunks = parse_document(
            b"Rooms can be reserved for two hours.\n\nTutoring sessions last 45 minutes.\n\nLaptops require a student ID.",
            "sample.txt", size=8, overlap=0)

    def test_relevant_retrieval(self):
        passages = [Chunk(1, 1, "Rooms can be reserved for two hours."),
                    Chunk(1, 2, "Tutoring sessions last 45 minutes.")]
        ranked = retrieve("How long do tutoring sessions last?", passages)
        self.assertIn("Tutoring", ranked[0][0].text)
        self.assertIn("[1]", extractive_answer("tutoring sessions", ranked))

    def test_no_evidence(self):
        ranked = retrieve("volcano eruption", self.chunks)
        self.assertEqual(ranked, [])
        self.assertIn("No matching evidence", extractive_answer("volcano eruption", ranked))

    def test_summary(self):
        self.assertIn("Rooms", extractive_summary(self.chunks))

    def test_invalid_inputs(self):
        for data, name in [(b"", "empty.txt"), (b"abc", "file.csv")]:
            with self.assertRaises(ValueError):
                parse_document(data, name)

    def test_overlap(self):
        chunks = parse_document(b"one two three four five six", "test.txt", size=4, overlap=2)
        self.assertEqual([c.text for c in chunks], ["one two three four", "three four five six"])


if __name__ == "__main__":
    unittest.main()
