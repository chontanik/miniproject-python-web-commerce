import sqlite3

def add_column():
    conn = sqlite3.connect('instance/database.sqlite')
    c = conn.cursor()
    try:
        c.execute("ALTER TABLE 'order' ADD COLUMN payment_slip VARCHAR(100)")
        print("Column 'payment_slip' added successfully.")
    except sqlite3.OperationalError as e:
        print(f"Error (maybe column exists): {e}")
    conn.commit()
    conn.close()

if __name__ == '__main__':
    add_column()
