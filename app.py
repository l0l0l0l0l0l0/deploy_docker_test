import json
import os
import socket
from datetime import datetime

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", 8080))

RESPONSE_TMPL = "HTTP/1.1 {status}\r\nContent-Type: application/json\r\nContent-Length: {length}\r\nConnection: close\r\n\r\n{body}"

ROUTES = {}

def route(path):
    def deco(fn):
        ROUTES[path] = fn
        return fn
    return deco


@route("GET /")
def index():
    return {"service": "demo", "version": "1.0.0"}

@route("GET /health")
def health():
    return {"status": "ok"}

@route("GET /time")
def time():
    return {"time": datetime.now().isoformat()}

@route("POST /echo")
def echo(body):
    try:
        return {"echo": json.loads(body) if body else {}}
    except json.JSONDecodeError:
        return {"echo": {"raw": body.decode("utf-8", "replace")}}


def parse_request(data):
    try:
        text = data.decode("utf-8", errors="replace")
        lines = text.split("\r\n")
        method, path, _ = lines[0].split(" ", 2)
        body_start = text.find("\r\n\r\n")
        body = data[body_start + 4:] if body_start != -1 else b""
        return method, path.split("?")[0], body
    except Exception:
        return "GET", "/", b""


def handle(conn):
    try:
        data = conn.recv(65536)
        if not data:
            return
        method, path, body = parse_request(data)
        key = f"{method} {path}"

        handler = ROUTES.get(key)
        if handler:
            if method == "POST":
                result = handler(body)
            else:
                result = handler()
            resp = json.dumps(result, ensure_ascii=False)
            status = "200 OK"
        else:
            resp = json.dumps({"error": "not found"})
            status = "404 Not Found"

        conn.sendall(RESPONSE_TMPL.format(
            status=status,
            length=len(resp),
            body=resp
        ).encode())
    except Exception:
        pass
    finally:
        conn.close()


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(128)
    print(f"Demo server listening on {HOST}:{PORT}")
    while True:
        conn, _ = s.accept()
        handle(conn)


if __name__ == "__main__":
    main()
