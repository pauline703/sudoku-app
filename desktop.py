
import threading
import webview

from werkzeug.serving import make_server
from app import app


if __name__ == "__main__":
    print("Starting Sudoku desktop app...", flush=True)

    server = make_server("127.0.0.1", 5001, app)

    server_thread = threading.Thread(
        target=server.serve_forever,
        daemon=True
    )
    server_thread.start()


    webview.create_window(
        title="Sudoku",
        url="http://127.0.0.1:5001",
        width=650,
        height=850,
        min_size=(500, 650)
    )

    try:
        webview.start()
    finally:
        server.shutdown()
        server.server_close ()
