import sqlite3
import pandas as pd # type: ignore
import schedule # type: ignore
import time

def check_for_alerts():
    conn = sqlite3.connect('system_logs.db')
    alerts = pd.read_sql_query("SELECT * FROM system_events WHERE severity IN ('high','critical') AND status='open'", conn)
    
    if not alerts.empty:
        print("🚨 ALERT DETECTED! Creating tickets...")
        for _, row in alerts.iterrows():
            create_ticket(row['event_type'], row['severity'])
            cursor = conn.cursor()
            cursor.execute("UPDATE system_events SET status='ticketed' WHERE id=?", (row['id'],))
            conn.commit()
    else:
        print("✅ No new alerts found.")
    conn.close()

def create_ticket(event_type, severity):
    conn = sqlite3.connect('system_logs.db')
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tickets (
        ticket_id INTEGER PRIMARY KEY,
        event_type TEXT,
        severity TEXT,
        ticket_status TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    cursor.execute('INSERT INTO tickets (event_type, severity, ticket_status) VALUES (?, ?, ?)',
                   (event_type, severity, 'open'))
    conn.commit()
    conn.close()
    print(f"🎟️ Ticket created for {event_type} ({severity})")

schedule.every(20).seconds.do(check_for_alerts)
print("🔄 Ticketing automation running...")
while True:
    schedule.run_pending()
    time.sleep(5)
