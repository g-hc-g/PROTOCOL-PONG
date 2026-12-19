import socket
import pickle

def check_server_for_userdata(mode, username, password):
    if len(password) >= 5:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(("localhost", 9993))

        message = client.recv(1024).decode()
        client.send(mode.encode())
        message = client.recv(1024).decode()
        client.send(username.encode())
        message = client.recv(1024).decode()
        client.send(password.encode())

        if client.recv(1024).decode() in ("Account created!", "Login successful!"):
            return True
        else:
            return False

def check_server_for_username(username):
    if len(username) >= 3:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(("localhost", 9993))

        message = client.recv(1024).decode()
        client.send("2".encode())
        message = client.recv(1024).decode()
        client.send(username.encode())

        if client.recv(1024).decode() == "Account Found!":
            return True
        else:
            return False

def get_user_id(username, password):
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(("localhost", 9993))

    message = client.recv(1024).decode()
    client.send("5".encode())
    message = client.recv(1024).decode()
    client.send(username.encode())
    message = client.recv(1024).decode()
    client.send(password.encode())

    return int(client.recv(1024).decode())

def get_username(ID):
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(("localhost", 9993))

    message = client.recv(1024).decode()
    client.send("6".encode())
    message = client.recv(1024).decode()
    client.send(ID.encode())

    return client.recv(1024).decode()

def get_leaderboard_data():
    # store lists in dictionary called levels - key will correspond to level_id
    # a list represents each level, and contains multiple lists:
        # index 0 --> player (string)
        # index 1 --> highscore achieved (integer)
        # index 2 --> date achieved (date)
        # index 3 --> list of abilities used (strings)
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(("localhost", 9993))

    message = client.recv(1024).decode()
    client.send("3".encode())
    message = client.recv(1024).decode()
    highscoredata = pickle.loads(client.recv(1024))
    abilitydata = pickle.loads(client.recv(1024))
    leveldata = pickle.loads(client.recv(1024))
    return highscoredata, abilitydata, leveldata

def consider_new_score(user_id, level_id, abilities, score, date):
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect(("localhost", 9993))

    message = client.recv(1024).decode()
    client.send("4".encode())
    message = client.recv(1024).decode()
    client.send(pickle.dumps([user_id, level_id, abilities, score, date]))
    if client.recv(1024).decode() == "New Highscore!":
        return True
    else:
        return False


