import database


def make_db(tmp_path):
    db_file = tmp_path / "NorthlineFitnessStudio.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)

    classes_before = database.query_all(db_file, "SELECT * FROM classes")
    bookings_before = database.query_all(db_file, "SELECT * FROM bookings")

    database.create_tables(db_file)

    classes_after = database.query_all(db_file, "SELECT * FROM classes")
    bookings_after = database.query_all(db_file, "SELECT * FROM bookings")

    assert len(classes_before) == 6
    assert len(bookings_before) == 5
    assert len(classes_after) == len(classes_before)
    assert len(bookings_after) == len(bookings_before)


def test_find_booking_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)

    booking = database.find_booking(db_file, "K500")

    assert booking["member"] == "Sam Ortiz"
    assert database.find_booking(db_file, "K50") is None


def test_sql_text_in_a_booking_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)

    booking = database.find_booking(db_file, "' OR 1=1 --")

    assert booking is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)

    request_number = database.add_change_request(db_file, "K500", "C12")

    request = database.find_request(db_file, request_number)

    assert request_number == 1
    assert request["booking_id"] == "K500"
    assert request["new_class_id"] == "C12"
    assert request["status"] == "pending"
    assert len(database.waiting_requests(db_file)) == 1


def test_approve_changes_the_class_once(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "K500", "C12")

    assert database.approve_request(db_file, 1) == "Request 1 approved."

    booking = database.find_booking(db_file, "K500")
    assert booking["class_id"] == "C12"

    old_class = database.find_class(db_file, "C10")
    new_class = database.find_class(db_file, "C12")

    assert old_class["spots_left"] == 5
    assert new_class["spots_left"] == 2

    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "K500", "C12")

    assert database.reject_request(db_file, 1) == "Request 1 rejected."

    booking = database.find_booking(db_file, "K500")
    assert booking["class_id"] == "C10"

    old_class = database.find_class(db_file, "C10")
    new_class = database.find_class(db_file, "C12")

    assert old_class["spots_left"] == 4
    assert new_class["spots_left"] == 3

    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.waiting_requests(db_file) == []

def test_status_report_counts_requests(tmp_path):
    db_file = make_db(tmp_path)

    database.add_change_request(db_file, "K500", "C11")
    database.add_change_request(db_file, "K501", "C12")

    report = database.status_report(db_file)

    assert report == [
        {"status": "pending", "requests": 2},
    ]

def test_approve_request_changes_booking(tmp_path):
    db_file = make_db(tmp_path)

    request_number = database.add_change_request(
        db_file, "K500", "C11"
    )

    database.approve_request(db_file, request_number)

    booking = database.find_booking(db_file, "K500")

    assert booking["class_id"] == "C11"

    request = database.find_request(db_file, request_number)
    assert request["status"] == "approved"


def test_approve_request_leaves_other_bookings_alone(tmp_path):
    db_file = make_db(tmp_path)

    other_booking_before = database.find_booking(db_file, "K501")

    request_number = database.add_change_request(
        db_file, "K500", "C11"
    )

    database.approve_request(db_file, request_number)

    other_booking_after = database.find_booking(db_file, "K501")

    assert other_booking_after == other_booking_before