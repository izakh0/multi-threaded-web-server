Multi-Threaded Web Server

--This is a small web server project written in Python. I used Python sockets instead of a web framework to understand how a basic HTTP server works--

---The server runs on 127.0.0.1:8080. When someone connects, the server creates a separate thread for that connection, so more than one client can be handled at the same time--

Requirements:

-Python 3
-No extra libraries are needed.
-How to Run

Open PowerShell inside the project folder and run:

python server.py

Then open this address in a browser:

http://127.0.0.1:8080/

To stop the server, press Ctrl + C in the PowerShell window.

Pages to Try

http://127.0.0.1:8080/

http://127.0.0.1:8080/public/welcome.html

http://127.0.0.1:8080/public/about.html

http://127.0.0.1:8080/public/contact.html

http://127.0.0.1:8080/assets/info.txt

What the Server Can Do

Serves static HTML, CSS, and text files.
Uses TCP sockets and HTTP/1.0 responses.
Creates a new thread for each client connection.
Returns 200 OK when a file exists.
Returns 404 Not Found when a page does not exist.
Returns 400 Bad Request for an invalid HTTP request.
Blocks access to the blocked folder.
Blocks directory traversal attempts such as ../...
Includes Content-Length, Content-Type, and Connection: close in responses.
Tests I Performed

I used these commands to test normal pages and error responses:

curl.exe -i http://127.0.0.1:8080/

curl.exe -i http://127.0.0.1:8080/does-not-exist.html

curl.exe -i http://127.0.0.1:8080/blocked/secret.html

curl.exe --path-as-is -i http://127.0.0.1:8080/../../etc/passwd

I also tested an invalid HTTP request with:

python -c "import socket; s=socket.socket(); s.connect(('127.0.0.1',8080)); s.sendall(b'NOT A VALID HTTP REQUEST\r\n\r\n'); print(s.recv(4096).decode()); s.close()"

Demo Video:

https://drive.google.com/file/d/1lzYBCqVKwgvv4j06iNJCGEx5phJ8MbLc/view?usp=drivesdk

  
