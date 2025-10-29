from multiprocessing import get_context
import socket
import time


from pykv.networking.server import Server


def send_msg(msg: bytes, host: str, port: int) -> bytes:
    server_addr = (host, port)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect(server_addr)
        s.sendall(msg)
        data = s.recv(1024)

    return data


def start_server(host: str, port: int):
    srv = Server(host, port)
    srv.run()


class TestServer:
    def test_run(self):
        host = "localhost"
        port = 8000
        ctx = get_context("spawn")
        sp = ctx.Process(target=start_server, args=(host, port))
        sp.start()
        time.sleep(0.1)
        msg = b"a test message"

        try:
            rsp = send_msg(msg, host, port)
        except Exception:
            raise
        finally:
            sp.terminate()
            sp.join(timeout=2)
        assert msg == rsp
