import socket

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
port = 8888

s.sendto(b'Hi, saya client. Terima Kasih!', ('127.0.0.1', port))
data, server_addr = s.recvfrom(1024)
print(data)
s.close()
