# database.py
# Author: Musfique Hossain Fahim

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Return the first row or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Save a database change and return the last inserted ID."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create tables and sample records."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_vehicle(db_file, vehicle_id):
    """Find a vehicle using its exact ID."""
    return query_one(
        db_file,
        "SELECT * FROM vehicles WHERE vehicle_id = ?",
        (vehicle_id,),
    )


def find_appointment(db_file, appointment_id):
    """Find an appointment using its exact ID."""
    return query_one(
        db_file,
        "SELECT * FROM appointments WHERE appointment_id = ?",
        (appointment_id,),
    )


def all_vehicles(db_file):
    """Return all vehicles."""
    return query_all(db_file, "SELECT * FROM vehicles ORDER BY vehicle_id")


def all_appointments(db_file):
    """Return all appointments."""
    return query_all(db_file, "SELECT * FROM appointments ORDER BY appointment_id")


def add_change_request(db_file, appointment_id, new_date):
    """File an appointment change for staff approval."""
    if find_appointment(db_file, appointment_id) is None:
        raise ValueError("Appointment not found.")
    sql = """
        INSERT INTO change_requests (appointment_id, new_date)
        VALUES (?, ?)
    """
    return change(db_file, sql, (appointment_id, new_date))


def find_request(db_file, number):
    """Find a change request by its number."""
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    """Return requests waiting for staff."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ? ORDER BY number",
        ("waiting",),
    )


def approve_request(db_file, number):
    """Approve a waiting request and update the appointment."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    conn = sqlite3.connect(db_file)
    conn.execute(
        "UPDATE appointments SET appointment_date = ? WHERE appointment_id = ?",
        (request["new_date"], request["appointment_id"]),
    )
    conn.execute(
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("approved", number),
    )
    conn.commit()
    conn.close()
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject a request without changing the appointment."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("rejected", number),
    )
    return f"Request {number} rejected."


def status_report(db_file):
    """Return the number of appointments by status."""
    sql = (
        "SELECT status, COUNT(*) AS appointments "
        "FROM appointments GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def update_vehicle_price(db_file, vehicle_id, price):
    """Update the price of a selected vehicle."""
    change(
        db_file,
        "UPDATE vehicles SET price = ? WHERE vehicle_id = ?",
        (price, vehicle_id),
    )


def vehicle_ids(db_file):
    """Return all vehicle IDs for the staff dropdown."""
    rows = query_all(db_file, "SELECT vehicle_id FROM vehicles ORDER BY vehicle_id")
    return [row["vehicle_id"] for row in rows]
