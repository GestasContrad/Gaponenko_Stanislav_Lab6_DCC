import json
from datetime import datetime
from lambda_function import lambda_handler


def make_event(method: str, path: str, body=None, raw_body: str | None = None) -> dict:
    if raw_body is not None:
        encoded_body = raw_body
    elif body is not None:
        encoded_body = json.dumps(body, ensure_ascii=False)
    else:
        encoded_body = None

    return {
        "rawPath": path,
        "body": encoded_body,
        "requestContext": {"http": {"method": method}},
    }


def test_time_returns_200_and_valid_timestamp():
    res = lambda_handler(make_event("GET", "/time"), None)
    assert res["statusCode"] == 200
    assert res["headers"]["Content-Type"] == "application/json"

    body = json.loads(res["body"])
    assert "time" in body
    datetime.strptime(body["time"], "%Y-%m-%d %H:%M:%S")


def test_echo_returns_message():
    res = lambda_handler(make_event("POST", "/echo", body={"message": "hello"}), None)
    assert res["statusCode"] == 200
    assert json.loads(res["body"]) == {"reply": "BROKEN_FOR_CI_DEMO"}


def test_echo_edge_empty_string_message():
    # Edge case: пустая строка является валидным типом str
    res = lambda_handler(make_event("POST", "/echo", body={"message": ""}), None)
    assert res["statusCode"] == 200
    assert json.loads(res["body"]) == {"reply": ""}


def test_echo_edge_unicode_and_special_chars():
    # Edge case: кириллица и спецсимволы
    text = "Привет, Lambda! 123 #@$%"
    res = lambda_handler(make_event("POST", "/echo", body={"message": text}), None)
    assert res["statusCode"] == 200
    assert json.loads(res["body"]) == {"reply": text}


def test_echo_negative_missing_message_field():
    # Negative case: нет обязательного ключа message
    res = lambda_handler(make_event("POST", "/echo", body={"text": "wrong key"}), None)
    assert res["statusCode"] == 400
    assert "error" in json.loads(res["body"])


def test_echo_negative_invalid_json():
    # Negative case: невалидный JSON
    res = lambda_handler(make_event("POST", "/echo", raw_body="{invalid json"), None)
    assert res["statusCode"] == 400
    assert json.loads(res["body"])["error"] == "invalid JSON"


def test_echo_negative_empty_body_and_wrong_type():
    # Negative case: пустое тело и нестроковый тип message
    res_empty = lambda_handler(make_event("POST", "/echo"), None)
    assert res_empty["statusCode"] == 400

    res_wrong_type = lambda_handler(make_event("POST", "/echo", body={"message": 42}), None)
    assert res_wrong_type["statusCode"] == 400


def test_unknown_path_and_wrong_method_return_404():
    # Negative case: неизвестный путь и неподдерживаемый HTTP-метод
    res_path = lambda_handler(make_event("GET", "/unknown"), None)
    assert res_path["statusCode"] == 404
    assert json.loads(res_path["body"]) == {"error": "not found"}

    res_method = lambda_handler(make_event("GET", "/echo"), None)
    assert res_method["statusCode"] == 404