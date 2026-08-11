import socket
import threading
import os
from urllib.parse import unquote

# Configuration
HOST = "127.0.0.1"
PORT = 8080
DOCUMENT_ROOT = os.path.abspath("static")

# Only these folders may be opened from the browser
ALLOWED_FOLDERS = ["public", "assets"]


def get_content_type(filepath):
    extension = os.path.splitext(filepath)[1].lower()

    if extension == ".html":
        return "text/html; charset=utf-8"
    elif extension == ".css":
        return "text/css; charset=utf-8"
    elif extension == ".txt":
        return "text/plain; charset=utf-8"
    elif extension == ".jpg" or extension == ".jpeg":
        return "image/jpeg"
    elif extension == ".png":
        return "image/png"
    else:
        return "application/octet-stream"


def send_response(client_socket, status, content, content_type="text/html; charset=utf-8"):
    response_header = (
        f"HTTP/1.0 {status}\r\n"
        f"Content-Length: {len(content)}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Connection: close\r\n"
        f"\r\n"
    )

    client_socket.sendall(response_header.encode("utf-8") + content)


def send_bad_request(client_socket):
    content = b"<h1>400 - Bad Request</h1>"
    send_response(client_socket, "400 Bad Request", content)


def handle_client(client_socket, address):
    print(f"[+] Connected to {address}")

    try:
        # Keep reading until the complete HTTP header arrives.
        request_bytes = b""

        while b"\r\n\r\n" not in request_bytes:
            data = client_socket.recv(1024)

            if not data:
                return

            request_bytes += data

            # Prevent an unusually large or invalid request
            if len(request_bytes) > 8192:
                send_bad_request(client_socket)
                return

        try:
            request_data = request_bytes.decode("ascii")
            request_line = request_data.split("\r\n")[0]
            parts = request_line.split()

            if len(parts) != 3:
                send_bad_request(client_socket)
                return

            method, path, protocol = parts

            if protocol not in ["HTTP/1.0", "HTTP/1.1"]:
                send_bad_request(client_socket)
                return

        except UnicodeDecodeError:
            send_bad_request(client_socket)
            return

        print(f"Browser requested: {path}")

        # This server supports GET requests only.
        if method != "GET":
            send_bad_request(client_socket)
            return

        # Decode paths such as %2e%2e before checking security.
        path = unquote(path)

        if path == "/":
            path = "/index.html"

        # Block directory traversal attempts.
        if ".." in path:
            print(f"[!] Blocked directory traversal attempt from {address}")
            content = b"<h1>403 - Forbidden</h1><p>Directory traversal is blocked.</p>"
            send_response(client_socket, "403 Forbidden", content)
            return

        # Block folders that are not listed above.
        path_parts = path.lstrip("/").split("/")

        if len(path_parts) > 1 and path_parts[0] not in ALLOWED_FOLDERS:
            content = b"<h1>403 - Forbidden</h1><p>This folder is not allowed.</p>"
            send_response(client_socket, "403 Forbidden", content)
            return

        filepath = os.path.abspath(
            os.path.join(DOCUMENT_ROOT, path.lstrip("/"))
        )

        # Extra safety check
        if not filepath.startswith(DOCUMENT_ROOT):
            content = b"<h1>403 - Forbidden</h1>"
            send_response(client_socket, "403 Forbidden", content)
            return

        if os.path.isfile(filepath):
            with open(filepath, "rb") as file:
                content = file.read()

            send_response(
                client_socket,
                "200 OK",
                content,
                get_content_type(filepath)
            )

        else:
            custom_404 = os.path.join(DOCUMENT_ROOT, "404.html")

            if os.path.isfile(custom_404):
                with open(custom_404, "rb") as file:
                    content = file.read()
            else:
                content = b"<h1>404 - File Not Found</h1>"

            send_response(client_socket, "404 Not Found", content)

    except Exception as error:
        print(f"[!] Something broke with {address}: {error}")

    finally:
        client_socket.close()
        print(f"[-] Dropped connection for {address}\n")


def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server_socket.bind((HOST, PORT))
    server_socket.listen(5)

    print(f"[*] Server listening on http://{HOST}:{PORT}")

    try:
        while True:
            client_socket, address = server_socket.accept()

            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, address)
            )

            client_thread.start()

    except KeyboardInterrupt:
        print("\n[*] Shutting down server manually...")

    finally:
        server_socket.close()


if __name__ == "__main__":
    start_server()