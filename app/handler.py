import base64
import binascii
import json
import logging
import os
import re


NOTE_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
REQUEST_ID = re.compile(r"[0-9A-Fa-f-]{36}")
ROUTES = {"GET /health", "PUT /notes/{id}", "GET /notes/{id}"}
LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(logging.INFO)


def response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, ensure_ascii=False),
    }


def notes_table():
    import boto3

    return boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def parse_note(event):
    raw = event.get("body")
    if not isinstance(raw, str) or len(raw) > 8192:
        return None
    try:
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw, validate=True).decode("utf-8")
        value = json.loads(raw)
    except (ValueError, binascii.Error):
        return None
    if not isinstance(value, dict):
        return None
    title, text = value.get("title"), value.get("text", "")
    if not isinstance(title, str) or not isinstance(text, str):
        return None
    if not 1 <= len(title.strip()) <= 120 or len(text) > 2000:
        return None
    return {"title": title.strip(), "text": text}


def handle_request(event):
    route = event.get("routeKey")
    if route == "GET /health":
        return response(200, {"status": "ok"})
    if route not in ("PUT /notes/{id}", "GET /notes/{id}"):
        return response(404, {"error": "Route not found"})

    note_id = (event.get("pathParameters") or {}).get("id")
    if not isinstance(note_id, str) or not NOTE_ID.fullmatch(note_id):
        return response(400, {"error": "Invalid note ID"})

    if route == "PUT /notes/{id}":
        fields = parse_note(event)
        if fields is None:
            return response(400, {"error": "Supply a non-empty title and optional text"})
        note = {"id": note_id, **fields}
        notes_table().put_item(Item=note)
        return response(200, note)

    note = notes_table().get_item(Key={"id": note_id}, ConsistentRead=True).get("Item")
    if note is None:
        return response(404, {"error": "Note not found"})
    return response(200, note)


def handler(event, context):
    result = handle_request(event)
    request_id = getattr(context, "aws_request_id", "")
    if REQUEST_ID.fullmatch(request_id):
        result["headers"]["X-Notes-Request-Id"] = request_id
        route = event.get("routeKey")
        LOGGER.info("notes_request id=%s route=%s status=%d", request_id,
                    route if route in ROUTES else "unknown", result["statusCode"])
    return result
