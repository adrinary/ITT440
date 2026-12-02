import socket
import ssl
import json
import os

SERVER_IP = '127.0.0.1'
PORT = 9000
BUFFER_SIZE = 4096

print("Available files:")
for f in os.listdir('.'):
    if os.path.isfile(f):
        print(f" - {f}")

filepath = input("\nEnter filename to upload: ").strip()
if not os.path.isfile(filepath):
    print("Error: File not found!")
    exit(1)

filename = os.path.basename(filepath)
filesize = os.path.getsize(filepath)

context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
context.check_hostname = False
context.verify_mode = ssl.CERT_NONE

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as raw_sock:
    with context.wrap_socket(raw_sock, server_hostname=SERVER_IP) as tls_sock:
        tls_sock.connect((SERVER_IP, PORT))
        print(f"[*] Connected via {tls_sock.version()} ({tls_sock.cipher()[0]})")

        header = json.dumps({"filename": filename, "filesize": filesize}).encode('utf-8') + b'\n'
        tls_sock.sendall(header)

        with open(filepath, 'rb') as f:
            while True:
                chunk = f.read(BUFFER_SIZE)
                if not chunk:
                    break
                tls_sock.sendall(chunk)

        print("[Server]", tls_sock.recv(1024).decode('utf-8'))
