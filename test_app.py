import unittest

from werkzeug.datastructures import MultiDict

from app import FIELDS, app


class ExamTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_form_and_health(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertEqual(home.text.count('type="number"'), 3)
        for name in FIELDS:
            self.assertIn(f'name="{name}"', home.text)
        self.assertEqual(self.client.get("/health").json, {"status": "ok"})

    def test_examples(self):
        for scores, expected in [((70, 90, 90), "Group C"), ((95, 75, 75), "Group E")]:
            result = self.client.post("/", data=dict(zip(FIELDS, scores)))
            self.assertEqual(result.status_code, 200)
            self.assertIn(f"<strong>{expected}</strong>", result.text)

    def test_score_limits(self):
        for score in [0, 100]:
            self.assertEqual(self.client.post("/", data=dict.fromkeys(FIELDS, score)).status_code, 200)
        for score in ["", -1, 101, "7.5", "NaN", "1e1", "<script>"]:
            self.assertEqual(self.client.post("/", data=dict.fromkeys(FIELDS, score)).status_code, 400)

    def test_missing_extra_and_duplicate_fields(self):
        scores = dict.fromkeys(FIELDS, 60)
        duplicate = MultiDict(scores)
        duplicate.add(FIELDS[0], "80")
        for data in [{}, {**scores, "name": "test"}, duplicate]:
            self.assertEqual(self.client.post("/", data=data).status_code, 400)
