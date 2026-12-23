import json
import unittest
from io import BytesIO
from unittest.mock import patch
from core import Chunk, generate_gemini


class GeminiTests(unittest.TestCase):
    @patch("core.urlopen")
    def test_request_and_response(self, urlopen):
        urlopen.return_value = BytesIO(json.dumps({
            "candidates": [{"content": {"parts": [{"text": "At 10 AM [1]"}]}}]
        }).encode())
        answer = generate_gemini("When?", [Chunk(1, 1, "Opens at 10 AM.")], "test-key")
        request = urlopen.call_args.args[0]
        self.assertIn("gemini-2.5-flash-lite:generateContent", request.full_url)
        self.assertIn("Opens at 10 AM.", request.data.decode())
        self.assertEqual(answer, "At 10 AM [1]")
