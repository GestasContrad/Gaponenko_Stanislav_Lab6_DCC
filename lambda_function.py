import json
from datetime import datetime


def response(status: int, payload: dict) -> dict:
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload, ensure_ascii=False),
    }


def lambda_handler(event: dict, context) -> dict:
    http = event.get("requestContext", {}).get("http", {})
    method = http.get("method")
    path = event.get("rawPath")

    if method == "GET" and path == "/time":
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return response(200, {"time": current_time})

    if method == "POST" and path == "/echo":
        raw_body = event.get("body")
        if not raw_body:
            return response(400, {"error": "request body is required"})

        try:
            data = json.loads(raw_body)
        except (json.JSONDecodeError, TypeError):
            return response(400, {"error": "invalid JSON"})

        if not isinstance(data, dict):
            return response(400, {"error": "JSON body must be an object"})

        if "message" not in data or not isinstance(data["message"], str):
            return response(400, {"error": "field 'message' must be a string"})

        return response(200, {"reply": data["message"]})

    return response(404, {"error": "not found"})