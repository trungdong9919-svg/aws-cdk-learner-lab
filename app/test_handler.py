import json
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


if __name__ == "__main__":
    unittest.main()
