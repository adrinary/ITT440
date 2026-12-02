import socket
import math
import os
from multiprocessing import Process

HOST = ''
PORT = 8889

MENU = (
    "\n=== Online Math Calculator ===\n"
    "1. Logarithmic - log(x)\n"
    "2. Square Root - sqrt(x)\n"
    "3. Exponential - exp(x)\n"
    "4. Power of 2  - x^2\n"
    "0. Exit / Terminate Connection\n"
    "Choose an option (0-4): "
)

def handle_client(conn, addr):
    pid = os.getpid()
    print(f"[+] Client {addr[0]}:{addr[1]} connected | Worker PID: {pid}")
    try:
        conn.sendall(MENU.encode('utf-8'))
        while True:
            choice_data = conn.recv(1024)
            if not choice_data:
                break
            choice = choice_data.decode('utf-8').strip()

            if choice == '0':
                print(f"[-] Client {addr[1]} (PID {pid}) chose to terminate.")
                conn.sendall(b"Goodbye! Connection terminated.\n")
                break

            if choice not in ('1', '2', '3', '4'):
                conn.sendall(("Invalid option. Try again.\n" + MENU).encode('utf-8'))
                continue

            conn.sendall(b"Enter a number: ")
            num_data = conn.recv(1024)
            if not num_data:
                break

            try:
                num = float(num_data.decode('utf-8').strip())
                if choice == '1':
                    if num <= 0:
                        result_str = "Error: log(x) requires x > 0."
                    else:
                        result_str = f"Result: log({num}) = {math.log(num):.6f}"
                elif choice == '2':
                    if num < 0:
                        result_str = "Error: sqrt(x) requires x >= 0."
                    else:
                        result_str = f"Result: sqrt({num}) = {math.sqrt(num):.6f}"
                elif choice == '3':
                    result_str = f"Result: exp({num}) = {math.exp(num):.6f}"
                elif choice == '4':
                    result_str = f"Result: {num}^2 = {math.pow(num, 2):.6f}"
            except ValueError:
                result_str = "Error: Please enter a valid numeric value."
            except OverflowError:
                result_str = "Error: Number too large (overflow)."

            print(f"[PID {pid} | Client {addr[1]}] Option {choice} -> {result_str}")
            reply = f"{result_str}\n{MENU}"
            conn.sendall(reply.encode('utf-8'))
    except Exception as e:
        print(f"[!] Error on PID {pid}: {e}")
    finally:
        conn.close()
        print(f"[*] Worker PID {pid} closed connection for {addr[1]}.")

if __name__ == '__main__':
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((HOST, PORT))
    server_sock.listen(5)
    print(f"[*] Multiprocessing Online Calculator Server listening on port {PORT}...")

    try:
        while True:
            conn, addr = server_sock.accept()
            p = Process(target=handle_client, args=(conn, addr))
            p.start()
            conn.close()
    finally:
        server_sock.close()
