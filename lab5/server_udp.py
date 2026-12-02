import socket

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
print("Berjaya buat soket UDP")

port = 8888
s.bind(('', port))
print("Berjaya bind soket UDP di port: " + str(port))
print("soket tengah menunggu client!")

while True:
    buffer, addr = s.recvfrom(1024)
    print("Dapat capaian dari: " + str(addr))
    print(buffer)
    s.sendto(b'Terima Kasih!', addr)
