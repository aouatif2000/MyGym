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

        CREATE TABLE IF NOT EXISTS check_ins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER REFERENCES members(id),
            location_id INTEGER REFERENCES locations(id),
            check_in_time DATETIME DEFAULT CURRENT_TIMESTAMP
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

    # Seed check_ins — ~3 months of realistic data with morning/lunch/evening peaks
    c.execute("SELECT COUNT(*) FROM check_ins")
    if c.fetchone()[0] == 0:
        import random
        from datetime import datetime, timedelta
        c.execute("SELECT id, location_id FROM members WHERE status='active'")
        active_members = c.fetchall()
        if active_members:
            peak_weights = {
                h: (5 if 7 <= h <= 9 else
                    3 if 12 <= h <= 14 else
                    4 if 17 <= h <= 20 else
                    1 if 6 <= h <= 21 else 0)
                for h in range(24)
            }
            hours = list(range(24))
            weights = [peak_weights[h] for h in hours]
            now = datetime.now()
            batch = []
            for day_offset in range(90):
                day = now - timedelta(days=day_offset)
                weekday = day.weekday()  # 0=Mon … 6=Sun
                # More check-ins on Mon/Wed/Thu/Sat, fewer on Sun/Tue/Fri
                daily_visits = random.randint(8, 18) if weekday in (0, 2, 3, 5) else random.randint(4, 12)
                for _ in range(daily_visits):
                    member_id, location_id = random.choice(active_members)
                    hour = random.choices(hours, weights=weights, k=1)[0]
                    minute = random.randint(0, 59)
                    ts = day.replace(hour=hour, minute=minute, second=0, microsecond=0)
                    batch.append((member_id, location_id, ts.strftime("%Y-%m-%d %H:%M:%S")))
            c.executemany(
                "INSERT INTO check_ins (member_id, location_id, check_in_time) VALUES (?,?,?)",
                batch
            )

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


# ── Check-in query functions ──────────────────────────────────────────────────

def get_peak_hours(location_id=None):
    """Return list of (hour, count) for hours 0–23, optionally filtered by location."""
    conn = get_connection()
    c = conn.cursor()
    loc_filter = "AND location_id = ?" if location_id else ""
    params = (location_id,) if location_id else ()
    c.execute(f"""
        SELECT CAST(strftime('%H', check_in_time) AS INTEGER) AS hour, COUNT(*) AS cnt
        FROM check_ins
        WHERE 1=1 {loc_filter}
        GROUP BY hour
        ORDER BY hour
    """, params)
    rows = {r[0]: r[1] for r in c.fetchall()}
    conn.close()
    return [(h, rows.get(h, 0)) for h in range(24)]


def get_checkins_heatmap(location_id=None):
    """Return a 7×24 numpy-style list-of-lists [day_of_week][hour] of check-in counts.
    day_of_week: 0=Mon … 6=Sun  (strftime('%w'): 0=Sun … 6=Sat → remapped)."""
    conn = get_connection()
    c = conn.cursor()
    loc_filter = "AND location_id = ?" if location_id else ""
    params = (location_id,) if location_id else ()
    # SQLite strftime %w: 0=Sun,1=Mon,...,6=Sat → convert to 0=Mon,...,6=Sun
    c.execute(f"""
        SELECT
            (CAST(strftime('%w', check_in_time) AS INTEGER) + 6) % 7 AS dow,
            CAST(strftime('%H', check_in_time) AS INTEGER) AS hour,
            COUNT(*) AS cnt
        FROM check_ins
        WHERE 1=1 {loc_filter}
        GROUP BY dow, hour
    """, params)
    matrix = [[0] * 24 for _ in range(7)]
    for dow, hour, cnt in c.fetchall():
        matrix[dow][hour] = cnt
    conn.close()
    return matrix


def get_bottleneck_slots(location_id=None, threshold=0.8):
    """Return list of (day_label, hour, count) for slots exceeding threshold of max hourly count."""
    matrix = get_checkins_heatmap(location_id)
    max_val = max(matrix[d][h] for d in range(7) for h in range(24))
    if max_val == 0:
        return []
    day_labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    cutoff = max_val * threshold
    slots = []
    for d in range(7):
        for h in range(24):
            if matrix[d][h] >= cutoff:
                slots.append((day_labels[d], h, matrix[d][h]))
    slots.sort(key=lambda x: -x[2])
    return slots


def get_daily_traffic(location_id=None):
    """Return list of (date_str, count) for the last 30 days, optionally by location."""
    conn = get_connection()
    c = conn.cursor()
    loc_filter = "AND location_id = ?" if location_id else ""
    params = (location_id,) if location_id else ()
    c.execute(f"""
        SELECT date(check_in_time) AS day, COUNT(*) AS cnt
        FROM check_ins
        WHERE check_in_time >= date('now', '-30 days')
        {loc_filter}
        GROUP BY day
        ORDER BY day
    """, params)
    rows = c.fetchall()
    conn.close()
    return rows


def get_daily_traffic_per_location():
    """Return dict {location_name: [(date_str, count), ...]} for last 30 days."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        SELECT loc.name, date(ci.check_in_time) AS day, COUNT(*) AS cnt
        FROM check_ins ci
        JOIN locations loc ON loc.id = ci.location_id
        WHERE ci.check_in_time >= date('now', '-30 days')
        GROUP BY loc.id, day
        ORDER BY loc.id, day
    """)
    from collections import defaultdict
    result = defaultdict(list)
    for loc_name, day, cnt in c.fetchall():
        result[loc_name].append((day, cnt))
    conn.close()
    return dict(result)

