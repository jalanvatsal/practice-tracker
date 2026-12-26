"""Run Neo's Lab locally."""

import socket
import webbrowser

import uvicorn

from .api import STATIC_DIR, app

HOST = "127.0.0.1"


class ServerError(Exception):
    """The interface can't be started."""


def serve(port: int, open_browser: bool = True) -> None:
    """Serve the interface until interrupted."""
    if not (STATIC_DIR / "index.html").exists():
        raise ServerError(
            "The interface hasn't been built yet. From the project folder, run:\n"
            "  cd web && npm install && npm run build"
        )

    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        listener.bind((HOST, port))
    except OSError:
        listener.close()
        raise ServerError(
            f"Port {port} is already in use. If Neo's Lab is already running, open "
            f"http://{HOST}:{port}, or choose another port with --port."
        ) from None
    # Accept connections from here on, so the browser can't arrive too early.
    listener.listen()

    url = f"http://{HOST}:{port}"
    print(f"Neo's Lab is running at {url} (press Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)
    uvicorn.Server(uvicorn.Config(app, log_level="warning")).run(sockets=[listener])
