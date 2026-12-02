import socket
import ssl
import json
import os
from _thread import start_new_thread

HOST = ''
PORT = 9000
STORAGE_DIR = 'server_storage'
BUFFER_SIZE = 4096

os.makedirs(STORAGE_DIR, exist_ok=True)

def recv_header(conn):
    header_bytes = b''
    while not header_bytes.endswith(b'\n'):
        chunk = conn.recv(1)
        if not chunk:
            return None
        header_bytes += chunk
    return json.loads(header_bytes.decode('utf-8'))

def handle_client(tls_conn, addr):
    try:
        print(f"[+] Encrypted TLS connection from {addr}")
        metadata = recv_header(tls_conn)
        if not metadata:
            return

        filename = os.path.basename(metadata['filename'])
        filesize = int(metadata['filesize'])
        save_path = os.path.join(STORAGE_DIR, filename)

        print(f"[*] Receiving '{filename}' ({filesize} bytes)...")
        remaining = filesize
        with open(save_path, 'wb') as f:
            while remaining > 0:
                chunk = tls_conn.recv(min(BUFFER_SIZE, remaining))
                if not chunk:
                    break
                f.write(chunk)
                remaining -= len(chunk)

        if remaining == 0:
            msg = f"SUCCESS: '{filename}' stored in {STORAGE_DIR}/"
            print(f"[+] {msg}")
            tls_conn.sendall(msg.encode('utf-8'))
        else:
            tls_conn.sendall(b"ERROR: Incomplete file transfer.")
    except Exception as e:
        print(f"[!] Error: {e}")
    finally:
        tls_conn.close()

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain(certfile='server.crt', keyfile='server.key')

server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_sock.bind((HOST, PORT))
server_sock.listen(5)

print(f"[*] Encrypted File Storage Server listening on port {PORT}...")

try:
    while True:
        raw_conn, addr = server_sock.accept()
        tls_conn = context.wrap_socket(raw_conn, server_side=True)
        start_new_thread(handle_client, (tls_conn, addr))
finally:
    server_sock.close()
