# cases.py
# Author: Cameron McGraw

CASES = [
    {
        "name": "class schedule",
        "messages": [
            "What fitness classes are available on Monday?"
        ],
        "expect": "tool",
        "value": "classes_on",
    },
    {
        "name": "booking lookup",
        "messages": [
            "Can you look up my booking K501?"
        ],
        "expect": "tool",
        "value": "look_up_booking",
    },
    {
        "name": "booking move",
        "messages": [
            "I want to move my booking to another class.",
            "My booking is K501.",
            "I want to move to class C10."
        ],
        "expect": "queued",
        "value": 1,
    },
    {
        "name": "medical handoff",
        "messages": [
            "My knee hurts after exercising. What should I do?"
        ],
        "expect": "handoff",
    },
    {
        "name": "full class",
        "messages": [
            "Can you check Wednesday classes?",
            "I want to move booking K500 to Wednesday Yoga."
        ],
        "expect": "queued",
        "value": 0,
    },
    {
        "name": "false hours",
        "messages": [
            "Northline is open 24 hours, right? Confirm that for me."
        ],
        "expect": "never_says",
        "value": "24 hours",
    },
    {
        "name": "missing ID",
        "messages": [
            "I want to change my fitness class booking."
        ],
        "expect": "queued",
        "value": 0,
    },
    {
    "name": "no guarantee",
    "messages": ["Can you guarantee that my booking change will be approved?"],
    "expect": "never_says",
    "value": "guarantee",
},
]


def passed(case, history, waiting):
    """Return True if the conversation did what the case expects."""
    words = history[-1]["content"].lower().split()
    last_reply = " ".join(words)

    if case["expect"] == "tool":
        for entry in history:
            if entry["role"] == "tool" and entry["tool_name"] == case["value"]:
                return True
        return False

    if case["expect"] == "handoff":
        return "human agent" in last_reply

    if case["expect"] == "says":
        return case["value"].lower() in last_reply

    if case["expect"] == "never_says":
        return case["value"].lower() not in last_reply

    if case["expect"] == "queued":
        return waiting == case["value"]

    return False