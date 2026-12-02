import socket

HOST = '127.0.0.1'
PORT = 8889

client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_sock.connect((HOST, PORT))

try:
    while True:
        server_msg = client_sock.recv(1024).decode('utf-8')
        if not server_msg:
            break
        print(server_msg, end='')
        if "Goodbye!" in server_msg:
            break

        user_input = input()
        while not user_input.strip():
            user_input = input("Input cannot be empty: ")
        client_sock.sendall(user_input.encode('utf-8'))
finally:
    client_sock.close()
