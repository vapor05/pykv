
from pykv.networking.server import Server


def main():
    srv = Server("localhost", 8000)
    
    try:
        srv.run()
    except KeyboardInterrupt:
        pass
