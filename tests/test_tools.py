import database
from tools import NorthlineFitnessTool

def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return NorthlineFitnessTool(db_file)

def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]

def test_lookup_finds_id_inside_customer_sentence(tmp_path):
    """Look up a booking ID included in the customer's sentence."""
    tools = make_tools(tmp_path)
    history = customer("Can you look up booking K500 for me?")

    reply = tools.run(
        "look_up_booking",
        {"booking_id": "Can you look up booking K500 for me?"},
        history
    )

    assert reply["booking_id"] == "K500"
    assert reply["member"] == "Sam Ortiz"


def test_booking_change_waits_for_staff_approval(tmp_path):
    """A move request stays pending until staff approves it."""
    tools = make_tools(tmp_path)
    history = customer("Please move booking K500 to class C12.")

    reply = tools.run(
        "request_booking_move",
        {"booking_id": "K500", "new_class_id": "C12"},
        history
    )

    booking = database.find_booking(tools.db_file, "K500")
    request = database.find_request(tools.db_file, 1)

    assert "A staff member must approve the change." in reply
    assert booking["class_id"] == "C10"
    assert request["new_class_id"] == "C12"
    assert request["status"] == "pending"


def test_unknown_tool_is_refused(tmp_path):
    """Refuse a tool name that is not available."""
    tools = make_tools(tmp_path)

    reply = tools.run("remove_member", {}, customer("Hello."))

    assert reply == "Unknown tool: remove_member"


def test_missing_value_is_refused(tmp_path):
    """Refuse a booking lookup when its ID is missing."""
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_booking",
        {"booking_id": ""},
        customer("Can you check my booking?")
    )

    assert reply == "Please provide a booking ID."

    def test_value_customer_never_typed_is_refused(tmp_path):
     """Refuse a real booking ID that the customer did not type."""
    tools = make_tools(tmp_path)

    reply = tools.run(
        "look_up_booking",
        {"booking_id": "K501"},
        customer("Can you check booking K500?")
    )

    assert "has not given that booking ID" in reply
    assert "K501" in reply