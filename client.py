import socket


def send_msg(msg: bytes, host: str, port: int) -> bytes:
    server_addr = (host, port)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect(server_addr)
        s.sendall(msg)
        data = s.recv(1024)

    return data


print(send_msg(b"test message", "localhost", 8000))
