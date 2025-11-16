import sqlite3
from sqlite3 import Error

DB_PATH = 'mock_db/rto_database.db'

def create_connection():
    """Create a database connection to the SQLite database."""
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row  # This allows accessing columns by name
    except Error as e:
        print(f"Error connecting to database: {e}")
    return conn

def fetch_vehicle_info(conn, plate_number):
    """
    Query vehicle information by number plate.
    :param conn: Connection object
    :param plate_number: The number plate to search for
    :return: A dictionary with vehicle info, or None if not found
    """
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM vehicle_records WHERE number_plate=?", (plate_number,))
        
        row = cur.fetchone()
        
        if row:
            # Convert the sqlite3.Row object to a standard dictionary
            return dict(row)
        else:
            return None
    except Error as e:
        print(f"An error occurred during fetch: {e}")
        return None

def update_vehicle_status(conn, plate_number, status, notes):
    """
    Update the status and notes of a vehicle.
    :param conn: Connection object
    :param plate_number: The number plate to update
    :param status: The new status
    :param notes: Notes (e.g., for recycling)
    :return: True if update was successful, False otherwise
    """
    sql = ''' UPDATE vehicle_records
              SET status = ? ,
                  notes = ?
              WHERE number_plate = ?'''
    try:
        cur = conn.cursor()
        cur.execute(sql, (status, notes, plate_number))
        conn.commit()
        return cur.rowcount > 0  # True if a row was affected
    except Error as e:
        print(f"An error occurred during update: {e}")
        return False