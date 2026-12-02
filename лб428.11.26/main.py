
import sqlite3

conn = sqlite3.connect("security.db")
cur = conn.cursor()

cur.execute("PRAGMA foreign_keys = ON")

# Створення таблиць

cur.execute("""
CREATE TABLE IF NOT EXISTS EventSources (
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE,
    location TEXT,
    type TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS EventTypes (
    id INTEGER PRIMARY KEY,
    type_name TEXT UNIQUE,
    severity TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS SecurityEvents (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME,
    source_id INTEGER,
    event_type_id INTEGER,
    message TEXT,
    ip_address TEXT,
    username TEXT,
    FOREIGN KEY (source_id) REFERENCES EventSources(id),
    FOREIGN KEY (event_type_id) REFERENCES EventTypes(id)
)
""")

# Реєстрація джерела подій

def add_source(name, location, type):
    cur.execute("""
    INSERT OR IGNORE INTO EventSources (name, location, type)
    VALUES (?, ?, ?)
    """, (name, location, type))
    conn.commit()


# Реєстрація типу подій

def add_type(name, severity):
    cur.execute("""
    INSERT OR IGNORE INTO EventTypes (type_name, severity)
    VALUES (?, ?)
    """, (name, severity))
    conn.commit()


# Запис нової події

def add_event(source, event_type, message, ip, username):
    cur.execute("""
    INSERT INTO SecurityEvents
    (timestamp, source_id, event_type_id, message, ip_address, username)
    VALUES (datetime('now'), ?, ?, ?, ?, ?)
    """, (source, event_type, message, ip, username))
    conn.commit()


# Невдалі входи за останні 24 години

def failed_logins():
    cur.execute("""
    SELECT SecurityEvents.*
    FROM SecurityEvents
    JOIN EventTypes ON SecurityEvents.event_type_id = EventTypes.id
    WHERE type_name = 'Login Failed'
    AND timestamp >= datetime('now', '-1 day')
    """)

    for row in cur.fetchall():
        print(row)


# Виявлення підбору пароля

def brute_force():
    cur.execute("""
    SELECT ip_address, COUNT(*)
    FROM SecurityEvents
    JOIN EventTypes ON SecurityEvents.event_type_id = EventTypes.id
    WHERE type_name = 'Login Failed'
    AND timestamp >= datetime('now', '-1 hour')
    AND ip_address IS NOT NULL
    GROUP BY ip_address
    HAVING COUNT(*) > 5
    """)

    for row in cur.fetchall():
        print(row)


# Критичні події за тиждень

def critical_events():
    cur.execute("""
    SELECT EventSources.name, SecurityEvents.timestamp,
           SecurityEvents.message
    FROM SecurityEvents
    JOIN EventTypes ON SecurityEvents.event_type_id = EventTypes.id
    JOIN EventSources ON SecurityEvents.source_id = EventSources.id
    WHERE severity = 'Critical'
    AND timestamp >= datetime('now', '-7 days')
    ORDER BY EventSources.name
    """)

    for row in cur.fetchall():
        print(row)


# Пошук за ключовим словом

def search_events(word):
    cur.execute("""
    SELECT * FROM SecurityEvents
    WHERE message LIKE ?
    """, ('%' + word + '%',))

    for row in cur.fetchall():
        print(row)


# Додавання типів подій

add_type("Login Success", "Informational")
add_type("Login Failed", "Warning")
add_type("Port Scan Detected", "Warning")
add_type("Malware Alert", "Critical")


# Додавання джерел подій

add_source("Firewall_A", "192.168.1.1", "Firewall")
add_source("Web_Server_Logs", "192.168.1.2", "Web Server")
add_source("IDS_Sensor_B", "192.168.1.3", "IDS")


# Додавання тестових подій

cur.execute("SELECT COUNT(*) FROM SecurityEvents")

if cur.fetchone()[0] == 0:

    for i in range(6):
        add_event(2, 2, "Wrong password", "192.168.1.100", "admin")

    add_event(2, 1, "Login successful", "192.168.1.10", "user")
    add_event(2, 2, "Wrong password", "192.168.1.20", "user")
    add_event(1, 3, "Port scan detected", "192.168.1.30", None)
    add_event(3, 4, "Malware detected", "192.168.1.40", None)
    add_event(1, 4, "Malware blocked", "192.168.1.50", None)
    add_event(2, 1, "Admin login successful", "192.168.1.60", "admin")


# Виведення результатів

print("\nLogin Failed за останні 24 години:")
failed_logins()

print("\nПотенційний підбір пароля:")
brute_force()

print("\nКритичні події за останній тиждень:")
critical_events()

print("\nПошук за словом Malware:")
search_events("Malware")

conn.close()
