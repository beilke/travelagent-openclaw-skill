import unittest

from fake_app import FakeApp, SharedChecks

QUERY = "/api/skill/query"


class QueryTravel(SharedChecks, FakeApp):
    script = "query_travel.py"
    prefix = "TRAVELAGENT"
    service_variable = "TRAVELAGENT_URL"
    options = {"query": "Have I been to Japan?"}

    def setUp(self):
        super().setUp()
        self.answers[QUERY] = (200, {"answer": "Yes, twice.", "conversation_id": "c-1", "places": ["Tokyo", "Osaka"]})

    def test_answer(self):
        code, out, _ = self.run_script("--query", "Have I been to Japan?")
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ["Yes, twice.", "", "📍 Places mentioned: Tokyo, Osaka", "",
                                            "[conversation: c-1]"])
        self.assertEqual(self.requests[-1][3], {"query": "Have I been to Japan?"})

    def test_words_of_the_user_arrive_unchanged(self):
        text = "--query $(id) `id` \"São Paulo\" 'x'\nEOF ; rm"
        code, _, _ = self.as_json(query=text, conversation_id="c-1")
        self.assertEqual(code, 0)
        self.assertEqual(self.requests[-1][3], {"query": text, "conversation_id": "c-1"})

    def test_question_too_long_or_empty(self):
        for query in ("x" * 2001, "  "):
            self.assertEqual(self.as_json(query=query)[0], 2)
        self.assertEqual(self.requests, [])

    def test_errors_of_the_app(self):
        for status, body, text in (
            (402, {"error": "Insufficient tokens", "message": "You have used all AI tokens of your plan."}, "used all AI tokens"),
            (403, {"error": "Permission denied"}, "no access to Travel Agent"),
            (404, {"detail": "Conversation not found"}, "Conversation not found"),
            (429, {}, "Too many requests"),
            (503, {"error": "The assistant is not available right now. Please try again."}, "not available right now"),
            (502, b"<html>", "has a problem (HTTP 502)"),
            (200, {"answer": ""}, "empty answer"),
        ):
            self.answers[QUERY] = (status, body)
            code, out, err = self.as_json()
            self.assertEqual((code, out), (1, ""))
            self.assertIn(text, err)


if __name__ == "__main__":
    unittest.main()
