import unittest

from src.api_client import BackendClient, BackendClientError


class FakeResponse:
    def __init__(self, status_code=200, data=None, text=""):
        self.status_code = status_code
        self._data = data or {}
        self.text = text

    def json(self):
        return self._data


class BrokenJsonResponse(FakeResponse):
    def json(self):
        raise ValueError("not json")


class FakeSession:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def post(self, url, json, timeout):
        self.calls.append({"url": url, "json": json, "timeout": timeout})
        if self.error:
            raise self.error
        return self.response

    def get(self, url, timeout):
        self.calls.append({"url": url, "timeout": timeout, "method": "GET"})
        if self.error:
            raise self.error
        return self.response


class BackendClientTest(unittest.TestCase):
    def test_posts_question_to_backend(self):
        session = FakeSession(FakeResponse(data={"answer": "ok"}))
        client = BackendClient("http://localhost:5000/ask", session=session)

        result = client.ask("解释 KNN")

        self.assertEqual(result, {"answer": "ok"})
        self.assertEqual(session.calls[0]["json"], {"question": "解释 KNN"})

    def test_raises_on_http_error(self):
        session = FakeSession(FakeResponse(status_code=500, text="server error"))
        client = BackendClient("http://localhost:5000/ask", session=session)

        with self.assertRaisesRegex(BackendClientError, "500"):
            client.ask("解释 KNN")

    def test_raises_on_invalid_json(self):
        session = FakeSession(BrokenJsonResponse(status_code=200, text="<html>bad</html>"))
        client = BackendClient("http://localhost:5000/ask", session=session)

        with self.assertRaisesRegex(BackendClientError, "JSON"):
            client.ask("解释 KNN")

    def test_rejects_blank_question(self):
        session = FakeSession(FakeResponse(data={"answer": "ok"}))
        client = BackendClient("http://localhost:5000/ask", session=session)

        with self.assertRaisesRegex(ValueError, "question"):
            client.ask(" ")

    def test_generation_timeout_has_safe_minimum(self):
        session = FakeSession(FakeResponse(data={"answer": "ok"}))
        client = BackendClient("http://localhost:5000/ask", timeout=10, session=session)

        client.ask("解释 KNN")

        self.assertEqual(session.calls[0]["timeout"], (5, 60))

    def test_diagnose_backend_reachable_even_when_get_is_method_not_allowed(self):
        session = FakeSession(FakeResponse(status_code=405, text="method not allowed"))
        client = BackendClient("http://localhost:5000/ask", session=session)

        result = client.diagnose()

        self.assertTrue(result.reachable)
        self.assertIn("可达", result.message)

    def test_diagnose_backend_reports_timeout(self):
        session = FakeSession(error=TimeoutError("timed out"))
        client = BackendClient("http://localhost:5000/ask", session=session)

        result = client.diagnose()

        self.assertFalse(result.reachable)
        self.assertIn("超时", result.message)


if __name__ == "__main__":
    unittest.main()
