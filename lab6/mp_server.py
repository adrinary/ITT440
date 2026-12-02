import socket
import sys
import time
import errno
import os
from multiprocessing import Process

ok_message = 'HTTP/1.0 200 OK\n\n'
nok_message = 'HTTP/1.0 404 NotFound\n\n'

def process_start(s_sock, s_addr):
    print(f'[+] Connected to {s_addr[0]}:{s_addr[1]} | Worker PID: {os.getpid()}')
    s_sock.send(str.encode('Welcome to the Server\n'))
    while True:
        data = s_sock.recv(2048)
        if not data:
            break
        print(f'[PID {os.getpid()}] Received from port {s_addr[1]}: {data.decode("utf-8")}')
        s_sock.sendall(str.encode(ok_message))
    print(f'[-] Client {s_addr[0]}:{s_addr[1]} disconnected (PID {os.getpid()} closed)')
    s_sock.close()

if __name__ == '__main__':
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('', 8888))
    print('listening...')
    s.listen(3)
    try:
        while True:
            try:
                s_sock, s_addr = s.accept()
                p = Process(target=process_start, args=(s_sock, s_addr))
                p.start()
                s_sock.close()
            except socket.error:
                print('got a socket error')
    except Exception as e:
        print('an exception occurred!')
        print(e)
    finally:
        s.close()
