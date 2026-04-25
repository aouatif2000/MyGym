import sqlite3
import hashlib
import os

DB_PATH = "mygym.db"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('owner', 'manager')),
            location_id INTEGER
        );

        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location_id INTEGER NOT NULL,
            join_date TEXT NOT NULL,
            membership_type TEXT,
            status TEXT DEFAULT 'active',
            referred_by INTEGER,
            promotion TEXT
        );

        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location_id INTEGER NOT NULL,
            contact_date TEXT NOT NULL,
            status TEXT DEFAULT 'contacted',
            source TEXT
        );
    """)

    # Seed locations
    c.execute("SELECT COUNT(*) FROM locations")
    if c.fetchone()[0] == 0:
        locations = [("Local 1",), ("Local 2",), ("Local 3",)]
        c.executemany("INSERT INTO locations (name) VALUES (?)", locations)
    else:
        # Migrate to standard location names
        c.execute("UPDATE locations SET name='Local 1' WHERE id=1")
        c.execute("UPDATE locations SET name='Local 2' WHERE id=2")
        c.execute("UPDATE locations SET name='Local 3' WHERE id=3")

    # Seed users
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        users = [
            ("owner",          hash_password("owner123"),   "owner",   None),
            ("manager_local1", hash_password("manager123"), "manager", 1),
            ("manager_local2", hash_password("manager123"), "manager", 2),
            ("manager_local3", hash_password("manager123"), "manager", 3),
        ]
        c.executemany("INSERT INTO users (username, password, role, location_id) VALUES (?,?,?,?)", users)

    # Seed members
    c.execute("SELECT COUNT(*) FROM members")
    if c.fetchone()[0] == 0:
        import random
        from datetime import datetime, timedelta
        names = ["Youssef", "Fatima", "Omar", "Aicha", "Mehdi", "Sara", "Amine", "Nadia",
                 "Karim", "Houda", "Rachid", "Samira", "Hicham", "Zineb", "Tariq", "Loubna",
                 "Khalid", "Meryem", "Saad", "Imane", "Ayoub", "Hafsa", "Bilal", "Soukaina"]
        promos = ["Summer2024", "Ramadan2024", "Back2School", "NewYear2025", "Standard"]
        sources = ["walk-in", "referral", "online", "event"]
        for i, name in enumerate(names):
            loc = (i % 3) + 1
            days_ago = random.randint(10, 365)
            join = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
            referred = random.choice([None, None, None, random.randint(1, i+1)]) if i > 3 else None
            c.execute("INSERT INTO members (name, location_id, join_date, membership_type, status, referred_by, promotion) VALUES (?,?,?,?,?,?,?)",
                      (name, loc, join, random.choice(["monthly","annual","quarterly"]), 
                       random.choice(["active","active","active","inactive"]),
                       referred, random.choice(promos)))

    # Seed leads
    c.execute("SELECT COUNT(*) FROM leads")
    if c.fetchone()[0] == 0:
        import random
        from datetime import datetime, timedelta
        lead_names = ["Hassan", "Kenza", "Adil", "Ghita", "Mouad", "Rim", "Othmane", "Yasmine",
                      "Zakaria", "Dounia", "Ilyas", "Chaima", "Reda", "Widad"]
        statuses = ["contacted", "contacted", "converted", "lost", "follow-up"]
        sources = ["walk-in", "referral", "online", "event"]
        for i, name in enumerate(lead_names):
            loc = (i % 3) + 1
            days_ago = random.randint(1, 90)
            date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
            c.execute("INSERT INTO leads (name, location_id, contact_date, status, source) VALUES (?,?,?,?,?)",
                      (name, loc, date, random.choice(statuses), random.choice(sources)))

    conn.commit()
    conn.close()

def authenticate(username, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, username, role, location_id FROM users WHERE username=? AND password=?",
              (username, hash_password(password)))
    user = c.fetchone()
    conn.close()
    if user:
        return {"id": user[0], "username": user[1], "role": user[2], "location_id": user[3]}
    return None

def get_locations():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, name FROM locations")
    rows = c.fetchall()
    conn.close()
    return rows

def get_kpis(location_id=None):
    conn = get_connection()
    c = conn.cursor()

    loc_filter = "AND m.location_id = ?" if location_id else ""
    params = (location_id,) if location_id else ()

    c.execute(f"SELECT COUNT(*) FROM members m WHERE m.status='active' {loc_filter}", params)
    active_members = c.fetchone()[0]

    c.execute(f"SELECT COUNT(*) FROM members m WHERE m.join_date >= date('now','-30 days') {loc_filter}", params)
    new_members = c.fetchone()[0]

    loc_filter_leads = "AND location_id = ?" if location_id else ""
    c.execute(f"SELECT COUNT(*) FROM leads WHERE 1=1 {loc_filter_leads}", params)
    total_leads = c.fetchone()[0]

    c.execute(f"SELECT COUNT(*) FROM leads WHERE status='converted' {loc_filter_leads}", params)
    converted = c.fetchone()[0]

    conversion_rate = round((converted / total_leads * 100), 1) if total_leads > 0 else 0

    c.execute(f"SELECT COUNT(*) FROM members m WHERE m.referred_by IS NOT NULL {loc_filter}", params)
    referrals = c.fetchone()[0]

    conn.close()
    return {
        "active_members": active_members,
        "new_members": new_members,
        "total_leads": total_leads,
        "conversion_rate": conversion_rate,
        "referrals": referrals
    }

def get_monthly_new_members(location_id=None):
    conn = get_connection()
    c = conn.cursor()
    loc_filter = "AND location_id = ?" if location_id else ""
    params = (location_id,) if location_id else ()
    c.execute(f"""
        SELECT strftime('%Y-%m', join_date) as month, COUNT(*)
        FROM members WHERE 1=1 {loc_filter}
        GROUP BY month ORDER BY month DESC LIMIT 6
    """, params)
    rows = c.fetchall()
    conn.close()
    rows.reverse()
    return rows

def get_location_comparison():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT l.name, COUNT(m.id)
        FROM locations l
        LEFT JOIN members m ON m.location_id = l.id AND m.status='active'
        GROUP BY l.id
    """)
    rows = c.fetchall()
    conn.close()
    return rows

def get_leads_table(location_id=None):
    conn = get_connection()
    c = conn.cursor()
    loc_filter = "AND l.location_id = ?" if location_id else ""
    params = (location_id,) if location_id else ()
    c.execute(f"""
        SELECT l.name, loc.name, l.contact_date, l.status, l.source
        FROM leads l JOIN locations loc ON l.location_id = loc.id
        WHERE 1=1 {loc_filter}
        ORDER BY l.contact_date DESC
    """, params)
    rows = c.fetchall()
    conn.close()
    return rows

def get_referral_stats(location_id=None):
    conn = get_connection()
    c = conn.cursor()
    loc_filter = "AND location_id = ?" if location_id else ""
    params = (location_id,) if location_id else ()
    c.execute(f"""
        SELECT m.name, COUNT(r.id) as referral_count
        FROM members m
        JOIN members r ON r.referred_by = m.id
        WHERE 1=1 {loc_filter.replace('location_id', 'm.location_id')}
        GROUP BY m.id ORDER BY referral_count DESC LIMIT 5
    """, params)
    rows = c.fetchall()
    conn.close()
    return rows
