-- schema.sql
-- Northline Fitness Studio: classes, bookings, and changes waiting for staff.

CREATE TABLE IF NOT EXISTS classes (
    class_id   TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    day        TEXT NOT NULL,
    time       TEXT NOT NULL,
    spots_left INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id TEXT PRIMARY KEY,
    member     TEXT NOT NULL,
    class_id   TEXT NOT NULL,
    status     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    request_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id   TEXT NOT NULL,
    new_class_id TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'pending'
);

INSERT OR IGNORE INTO classes (class_id, name, day, time, spots_left) VALUES
    ('C10', 'Spin', 'Monday', '6:00 pm', 4),
    ('C11', 'Yoga', 'Monday', '7:00 pm', 6),
    ('C12', 'Pilates', 'Tuesday', '5:30 pm', 3),
    ('C13', 'Strength Training', 'Wednesday', '6:00 pm', 8),
    ('C14', 'Yoga', 'Wednesday', '7:00 pm', 0),
    ('C15', 'Spin', 'Thursday', '6:30 pm', 5);

INSERT OR IGNORE INTO bookings (booking_id, member, class_id, status) VALUES
    ('K500', 'Sam Ortiz', 'C10', 'booked'),
    ('K501', 'Jordan Lee', 'C11', 'booked'),
    ('K502', 'Taylor Smith', 'C12', 'booked'),
    ('K503', 'Alex Morgan', 'C13', 'booked'),
    ('K504', 'Casey Brown', 'C15', 'cancelled');