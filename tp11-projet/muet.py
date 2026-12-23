import socket

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 8998))
s.listen()
s.settimeout(1)

print("serveur muet sur le port 8998 (Ctrl+C pour arreter)", flush=True)

connexions = []

while True:
    try:
        connexions.append(s.accept()[0])
    except TimeoutError:
        pass
