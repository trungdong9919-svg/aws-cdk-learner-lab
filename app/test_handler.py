import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from handler import handler


class NotesTest(unittest.TestCase):
    def test_put_and_get(self):
        with patch("handler.notes_table") as table:
            result = handler({
                "routeKey": "PUT /notes/{id}",
                "pathParameters": {"id": "first"},
                "body": json.dumps({"title": "  Ghi chú  ", "text": "Nội dung"}),
            }, None)
            self.assertEqual(result["statusCode"], 200)
            item = {"id": "first", "title": "Ghi chú", "text": "Nội dung"}
            table.return_value.put_item.assert_called_once_with(Item=item)
            table.return_value.get_item.return_value = {"Item": item}
            result = handler({"routeKey": "GET /notes/{id}", "pathParameters": {"id": "first"}}, None)
            self.assertEqual(json.loads(result["body"]), item)

    def test_invalid_body_skips_database(self):
        with patch("handler.notes_table") as table:
            result = handler({
                "routeKey": "PUT /notes/{id}", "pathParameters": {"id": "first"}, "body": "{}",
            }, None)
            self.assertEqual(result["statusCode"], 400)
            table.assert_not_called()

    def test_missing_note(self):
        with patch("handler.notes_table") as table:
            table.return_value.get_item.return_value = {}
            result = handler({"routeKey": "GET /notes/{id}", "pathParameters": {"id": "missing"}}, None)
            self.assertEqual(result["statusCode"], 404)

    def test_health_and_invalid_id(self):
        self.assertEqual(handler({"routeKey": "GET /health"}, None)["statusCode"], 200)
        result = handler({"routeKey": "GET /notes/{id}", "pathParameters": {"id": "?"}}, None)
        self.assertEqual(result["statusCode"], 400)

    def test_invalid_input_is_rejected_without_touching_the_table(self):
        event = {"routeKey": "PUT /notes/{id}", "pathParameters": {"id": "week2"}}
        invalid_bodies = {
            "malformed JSON": '{"title":',
            "missing title": '{}',
            "blank title": '{"title": "  "}',
            "wrong type": '{"title": "Valid", "text": 3}',
            "too much text": json.dumps({"title": "Valid", "text": "a" * 2001}),
            "title too long": json.dumps({"title": "a" * 121}),
            "array instead of object": '["note"]',
        }
        with patch("handler.notes_table") as table:
            for label, body in invalid_bodies.items():
                with self.subTest(label=label):
                    self.assertEqual(handler({**event, "body": body}, None)["statusCode"], 400)
            table.assert_not_called()

    def test_overwrite_then_read_latest_note(self):
        notes = {}
        with patch("handler.notes_table") as table:
            store = table.return_value
            store.put_item.side_effect = lambda Item: notes.update({Item["id"]: Item})
            store.get_item.side_effect = lambda Key, ConsistentRead: {"Item": notes[Key["id"]]}
            key = {"pathParameters": {"id": "week2"}}
            for title in ("Bản đầu", "Bản sửa"):
                event = {**key, "routeKey": "PUT /notes/{id}", "body": json.dumps({"title": title})}
                self.assertEqual(handler(event, None)["statusCode"], 200)
            result = handler({**key, "routeKey": "GET /notes/{id}"}, None)
            self.assertEqual(json.loads(result["body"]), {"id": "week2", "title": "Bản sửa", "text": ""})
            store.get_item.assert_called_once_with(Key={"id": "week2"}, ConsistentRead=True)

    def test_invalid_request_log_contains_only_correlation_fields(self):
        context = SimpleNamespace(aws_request_id="dcb4ff5b-eb0e-4d49-94c1-5d35239a9712")
        event = {
            "routeKey": "PUT /notes/{id}",
            "pathParameters": {"id": "personal-key"},
            "body": '{"text":"private note"}',
            "headers": {"authorization": "private header"},
        }
        with self.assertLogs("handler", level="INFO") as capture:
            result = handler(event, context)
        self.assertEqual(result["headers"]["X-Notes-Request-Id"], context.aws_request_id)
        self.assertEqual(capture.records[0].getMessage(),
                         f"notes_request id={context.aws_request_id} route=PUT /notes/{{id}} status=400")


if __name__ == "__main__":
    unittest.main()
