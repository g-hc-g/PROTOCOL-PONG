import sqlite3
import hashlib

# Connect to the SQLite database
connection = sqlite3.connect("userdata.db")
cursor = connection.cursor()

# userdata
cursor.execute("""
CREATE TABLE IF NOT EXISTS userdata (
    ID INTEGER PRIMARY KEY,
    username VARCHAR(12) NOT NULL,
    password varchar(255) NOT NULL
)
""")

# leveldata
cursor.execute("""
CREATE TABLE IF NOT EXISTS leveldata (
    level_id INTEGER PRIMARY KEY,
    boss VARCHAR(20) NOT NULL
)
""")

# highscoredata
cursor.execute("""
CREATE TABLE IF NOT EXISTS highscoredata (
    highscore_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    level_id INTEGER NOT NULL,
    highscore INTEGER NOT NULL,
    date_achieved DATE,
    FOREIGN KEY (account_id) REFERENCES userdata(ID),
    FOREIGN KEY (level_id) REFERENCES leveldata(level_id)
)
""")

# abilitydata
cursor.execute("""
CREATE TABLE IF NOT EXISTS abilitydata (
    ability_name VARCHAR(50) NOT NULL,
    highscore_id INTEGER NOT NULL,
    FOREIGN KEY (highscore_id) REFERENCES highscoredata(highscore_id),
    PRIMARY KEY (ability_name, highscore_id)
)
""")

# level instances
predefined_levels = [
    (1, "Max Terminus"),
    (3, "Red Rupture"),
    (4, "Nolan"),
    (6, "G0blin"),
    (7, "Aio")
]

# insert predefined levels if they dont already exist
for level_id, boss in predefined_levels:
    cursor.execute("""
    INSERT OR IGNORE INTO leveldata (level_id, boss)
    VALUES (?, ?)
    """, (level_id, boss))

connection.commit()
connection.close()

