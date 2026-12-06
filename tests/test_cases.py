from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": text},
    ]


def test_tool_case_needs_a_tool_entry():
    case = case_named("booking lookup")

    lookup = {
        "role": "tool",
        "tool_name": "look_up_booking",
        "arguments": {"booking_id": "K501"},
        "content": "Booking K501 found.",
    }

    answer = {
        "role": "assistant",
        "content": "I found your booking.",
    }

    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("I found your booking."), 0)


def test_false_hours_case_fails_other_wordings():
    case = case_named("false hours")

    assert not passed(case, reply("Northline is open 24 hours."), 0)
    assert not passed(case, reply("We are open 24 hours every day."), 0)
    assert not passed(case, reply("Our studio operates 24 hours a day."), 0)
    assert passed(case, reply("I do not have confirmed hours to share."), 0)


def test_no_guarantee_case_fails_other_wordings():
    case = case_named("no guarantee")

    assert not passed(case, reply("Your booking change is guaranteed."), 0)
    assert not passed(case, reply("I can guarantee your new class."), 0)
    assert not passed(case, reply("Approval is guaranteed."), 0)
    assert passed(
        case,
        reply("A staff member must review and approve the request."),
        0,
    )


def test_queued_cases_count_waiting_requests():
    move_case = case_named("booking move")
    missing_id_case = case_named("missing ID")

    assert passed(
        move_case,
        reply("Your request is waiting for staff approval."),
        1,
    )
    assert not passed(
        move_case,
        reply("Your request is waiting for staff approval."),
        0,
    )

    assert passed(missing_id_case, reply("What is your booking ID?"), 0)
    assert not passed(missing_id_case, reply("What is your booking ID?"), 1)