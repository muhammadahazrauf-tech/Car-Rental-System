"""Socket.IO instance and the broadcast helper."""
from flask_socketio import SocketIO

socketio = SocketIO()


def announce(message, *events):
    """Tell every open browser that something changed."""
    for event in events:
        socketio.emit(event, {})
    socketio.emit("notification", {"message": message})
