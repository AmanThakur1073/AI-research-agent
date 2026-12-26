import unittest
from unittest.mock import Mock, patch

import httpx
from api_retry import retry_call, is_temporary_gemini_error


class RetryTests(unittest.TestCase):
    @patch("api_retry.time.sleep")
    def test_temporary_error_recovers(self, sleep):
        operation = Mock(side_effect=[httpx.ReadTimeout("timeout"), "ok"])
        self.assertEqual(retry_call(operation, is_temporary_gemini_error), "ok")
        self.assertEqual(operation.call_count, 2)
        sleep.assert_called_once_with(2)

    @patch("api_retry.time.sleep")
    def test_permanent_error_is_not_retried(self, sleep):
        operation = Mock(side_effect=ValueError("invalid input"))
        with self.assertRaises(ValueError):
            retry_call(operation, is_temporary_gemini_error)
        self.assertEqual(operation.call_count, 1)
        sleep.assert_not_called()

    @patch("api_retry.time.sleep")
    def test_retry_limit(self, sleep):
        operation = Mock(side_effect=httpx.ReadTimeout("timeout"))
        with self.assertRaises(httpx.ReadTimeout):
            retry_call(operation, is_temporary_gemini_error, max_attempts=3)
        self.assertEqual(operation.call_count, 3)
        self.assertEqual(sleep.call_count, 2)


if __name__ == "__main__":
    unittest.main()
