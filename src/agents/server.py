import socketio
import eventlet
from eventlet import wsgi

# Server Socket.IO
sio = socketio.Server(
    async_mode="eventlet",
    cors_allowed_origins="*",
    transports=["websocket"]
)

app = socketio.WSGIApp(sio)

@sio.event
def connect(sid, environ):
    print(f"Cliente conectado: {sid}")

@sio.event
def disconnect(sid):
    print(f"Cliente desconectado: {sid}")

@sio.event
def message(sid, data):
    print(f"Mensagem de {sid}: {data}")
    sio.send(f"Echo: {data}", to=sid)

@sio.event
def custom_event(sid, data):
    print("Evento custom:", data)
    sio.emit("custom_event", {"ok": True}, to=sid)

if __name__ == "__main__":
    print("Socket.IO via WebSocket em http://localhost:5000")
    wsgi.server(eventlet.listen(("0.0.0.0", 5000)), app)
