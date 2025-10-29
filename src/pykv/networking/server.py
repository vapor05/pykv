import selectors
import socket
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class Server:
    def __init__(self, host: str, port: int) -> None:
        self.host = host
        self.port = port
        self._sel = selectors.DefaultSelector()

    def run(self) -> None:
        sock = socket.socket()
        sock.bind(("localhost", 8000))
        sock.listen()
        sock.setblocking(False)
        self._sel.register(sock, selectors.EVENT_READ, self.accept)

        while True:
            events = self._sel.select()

            for key, mask in events:
                callback = key.data
                callback(key.fileobj, mask)

    def accept(self, sock: socket.socket, mask: int):
        conn, addr = sock.accept()
        logger.debug(f"accepted {conn} from {addr}")
        conn.setblocking(False)
        self._sel.register(conn, selectors.EVENT_READ, self.read)

    def read(self, conn: socket.socket, mask: int):
        data = conn.recv(1024)

        if data:
            logger.debug(f"echoing {repr(data)} to {conn}")
            conn.send(data)
        else:
            logger.debug(f"closing {conn}")
            self._sel.unregister(conn)
            conn.close()


