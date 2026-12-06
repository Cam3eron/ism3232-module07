# database.py
# Author: Cameron McGraw

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_class(db_file, class_id):
    """Find one class by its class ID."""
    return query_one(db_file, "SELECT * FROM classes WHERE class_id = ?", (class_id,))


def find_booking(db_file, booking_id):
    """Find one booking by its booking ID."""
    return query_one(
        db_file, "SELECT * FROM bookings WHERE booking_id = ?", (booking_id,)
    )


def classes_on(db_file, day):
    """Find all classes scheduled on a particular day."""
    return query_all(
        db_file,
        """
        SELECT * FROM classes
        WHERE LOWER(day) = LOWER(?)
        ORDER BY time
        """,
        (day,),
    )


def add_change_request(db_file, booking_id, new_class_id):
    """File a class change request for staff approval."""
    return change(
        db_file,
        """
        INSERT INTO change_requests (booking_id, new_class_id)
        VALUES (?, ?)
        """,
        (booking_id, new_class_id),
    )


def find_request(db_file, request_id):
    """Find one change request by its ID."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE request_id = ?", (request_id,)
    )


def waiting_requests(db_file):
    """Find all requests waiting for staff review."""
    return query_all(
        db_file,
        """
        SELECT * FROM change_requests
        WHERE status = 'pending'
        ORDER BY request_id
        """,
    )


def approve_request(db_file, request_id):
    """Approve a class change and update class availability."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row

    try:
        with conn:
            request = conn.execute(
                """
                SELECT booking_id, new_class_id, status
                FROM change_requests
                WHERE request_id = ?
                """,
                (request_id,),
            ).fetchone()

            if request is None:
                return f"There is no request {request_id}."

            if request["status"] != "pending":
                return f"Request {request_id} is already {request['status']}."

            booking = conn.execute(
                """
                SELECT class_id, status
                FROM bookings
                WHERE booking_id = ?
                """,
                (request["booking_id"],),
            ).fetchone()

            if booking is None or booking["status"] != "booked":
                return "The original booking is no longer active."

            old_class_id = booking["class_id"]
            new_class_id = request["new_class_id"]

            new_class = conn.execute(
                "SELECT spots_left FROM classes WHERE class_id = ?", (new_class_id,)
            ).fetchone()

            if new_class is None:
                return "The requested class does not exist."

            if old_class_id == new_class_id:
                return "The booking is already in this class."

            if new_class["spots_left"] <= 0:
                return "The requested class is full."

            conn.execute(
                "UPDATE bookings SET class_id = ? WHERE booking_id = ?",
                (new_class_id, request["booking_id"]),
            )

            conn.execute(
                "UPDATE classes SET spots_left = spots_left + 1 WHERE class_id = ?",
                (old_class_id,),
            )

            conn.execute(
                "UPDATE classes SET spots_left = spots_left - 1 WHERE class_id = ?",
                (new_class_id,),
            )

            conn.execute(
                """
                UPDATE change_requests
                SET status = 'approved'
                WHERE request_id = ?
                """,
                (request_id,),
            )

        return f"Request {request_id} approved."

    finally:
        conn.close()


def reject_request(db_file, request_id):
    """Reject a class change without changing the booking."""
    request = find_request(db_file, request_id)

    if request is None:
        return f"There is no request {request_id}."

    if request["status"] != "pending":
        return f"Request {request_id} is already {request['status']}."

    change(
        db_file,
        """
        UPDATE change_requests
        SET status = 'rejected'
        WHERE request_id = ?
        """,
        (request_id,),
    )

    return f"Request {request_id} rejected."


def all_bookings(db_file):
    """Return all bookings from the database."""
    return query_all(db_file, "SELECT * FROM bookings ORDER BY booking_id")


def all_classes(db_file):
    """Return all classes from the database."""
    return query_all(db_file, "SELECT * FROM classes ORDER BY class_id")

def status_report(db_file):
    """Return how many booking change requests have each status."""
    sql = (
        "SELECT status, COUNT(*) AS requests "
        "FROM change_requests "
        "GROUP BY status "
        "ORDER BY status"
    )
    return query_all(db_file, sql)

def reset_database(db_file):
    """Delete all Northline tables, then rebuild them from schema.sql."""
    conn = sqlite3.connect(db_file)

    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS bookings")
    conn.execute("DROP TABLE IF EXISTS classes")

    conn.commit()
    conn.close()

    create_tables(db_file)