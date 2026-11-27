from http.server import BaseHTTPRequestHandler, HTTPServer
from lambda_function import lambda_handler

HOST = "127.0.0.1"
PORT = 8000


class LambdaAdapterHandler(BaseHTTPRequestHandler):
    def _dispatch(self, method: str) -> None:
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8") if content_length else None

        # HTTP-запрос в формат AWS Lambda (HTTP API / Function URL)
        raw_path = self.path.split("?", 1)[0]
        event = {
            "rawPath": raw_path,
            "body": body,
            "requestContext": {"http": {"method": method}},
        }

        result = lambda_handler(event, None)

        self.send_response(result["statusCode"])
        for header_name, header_value in result.get("headers", {}).items():
            self.send_header(header_name, header_value)
        self.end_headers()
        self.wfile.write(result["body"].encode("utf-8"))

    def do_GET(self) -> None:
        self._dispatch("GET")

    def do_POST(self) -> None:
        self._dispatch("POST")


def main() -> None:
    server = HTTPServer((HOST, PORT), LambdaAdapterHandler)
    print(f"Local Lambda runner started at http://{HOST}:{PORT} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()