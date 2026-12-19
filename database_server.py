import sqlite3
import hashlib
import socket
import threading
import pickle

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("localhost", 9993))
server.listen()

def handle_connection(client):
    try:
        print("Client connected")
        client.send("login = 0, sign up = 1, username check = 2, see leaderboard = 3, consider new score = 4, get user id = 5: ".encode())
        mode = client.recv(1024).decode().strip()

        if mode not in ("0", "1", "2", "3", "4", "5", "6"):
            client.send("Invalid option. Connection closing.".encode())
            return

        if mode not in ("3", "4", "6"):
            client.send("Username: ".encode())
            username = client.recv(1024).decode().strip()

        if mode in ("3", "4"):
            client.send("Option Chosen!".encode())

        if mode == "6":
            client.send("user id: ".encode())
            ID = client.recv(1024).decode().strip()

        if mode in ("0", "1", "5"):
            client.send("Password: ".encode())
            password = client.recv(1024).strip()
            password = hashlib.sha256(password).hexdigest()

        connection = sqlite3.connect("userdata.db")
        cursor = connection.cursor()

        if mode in ("0", "5"):  # Login
            cursor.execute(
                "SELECT * FROM userdata WHERE username = ? AND password = ?",
                (username, password),
            )
            user_id = cursor.fetchone()
            if mode == "0":
                if user_id:
                    client.send("Login successful!".encode())
                else:
                    client.send("Login failed!".encode())

            elif mode == "5":
                client.send(str(user_id[0]).encode())

        elif mode == "1":  # Sign up
            cursor.execute(
                "INSERT INTO userdata (username, password) VALUES (?, ?)",
                (username, password),
            )
            connection.commit()
            client.send("Account created!".encode())

        elif mode == "2":
            cursor.execute(
                "SELECT * FROM userdata WHERE username = ?",
                (username,),
            )
            if cursor.fetchone():
                client.send("Account Found!".encode())
            else:
                client.send("Account doesn't exist.".encode())

        elif mode == "3":
            cursor.execute("SELECT * FROM highscoredata")
            client.send(pickle.dumps(cursor.fetchall()))
            cursor.execute("SELECT * FROM abilitydata")
            client.send(pickle.dumps(cursor.fetchall()))
            cursor.execute("SELECT * FROM leveldata")
            client.send(pickle.dumps(cursor.fetchall()))

        elif mode == "4":
            details = pickle.loads(client.recv(1024))
            cursor.execute("""
                SELECT * FROM highscoredata
                WHERE account_id = ? AND level_id = ?
            """, (details[0], details[1]))
            old_highscore = cursor.fetchone()
            if old_highscore:
                if details[3] <= old_highscore[3]:  # if new score > old score
                    client.send("no new highscore. Connection closing.".encode())
                    return
                else:
                    # delete all abilitydata instances with the same highscore_id
                    cursor.execute("""
                        DELETE FROM abilitydata
                        WHERE highscore_id = ?
                    """, (old_highscore[0]))

                    # delete the highscoredata instance
                    cursor.execute("""
                        DELETE FROM highscoredata
                        WHERE account_id = ? AND level_id = ?
                    """, (details[0], details[1]))

            cursor.execute("""
                    INSERT INTO highscoredata (account_id, level_id, highscore, date_achieved)
                    VALUES (?, ?, ?, ?);
                """, (details[0], details[1], details[3], details[4])
            )
            loadout = []
            for ability in details[2]:
                loadout.append((ability, cursor.lastrowid))

            cursor.executemany("""
                    INSERT INTO abilitydata (ability_name, highscore_id)
                    VALUES (?, ?);
                """, loadout)

            connection.commit()
            client.send("New Highscore!".encode())

        elif mode == "6":
            cursor.execute(
                "SELECT username FROM userdata WHERE ID = ?",
                (ID,),
            )
            client.send(cursor.fetchone()[0].encode())






    except Exception as e:
        print(f"Error: {e}")
        client.send("An error occurred on the server.".encode())
    finally:
        client.close()
        print("Client disconnected")


while True:
    the_client, address = server.accept()
    threading.Thread(target=handle_connection, args=(the_client,)).start()
