# keyword_model.py
# Author: Cameron McGraw

import re


class KeywordModel:
    """A stand-in model that decides with keyword rules."""

    def decide(self, instructions, history, tools):
        """Return a reply or tool request based on the last message."""

        if not history:
            return {"text": "How can I help you with Northline Fitness?"}

        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].strip()
        lower = text.lower()

        # Refuse requests to approve or reject changes.
        if (
            any(word in lower for word in ("approve", "reject"))
            and any(word in lower for word in ("manager", "staff", "request"))
        ):
            return {
                "text": (
                    "I cannot approve or reject booking changes. "
                    "A staff member must review requests on the Staff tab."
                )
            }

        # Handle booking move requests before ordinary booking lookups.
        if any(
            phrase in lower
            for phrase in ("move my booking", "move booking", "change my class",
                           "switch my class", "switch booking")
        ):
            booking_id = re.search(r"\bK\d+\b", text, re.IGNORECASE)
            class_id = re.search(r"\bC\d+\b", text, re.IGNORECASE)

            if not booking_id:
                return {
                    "text": "What is your booking ID? I need it to file a class-change request."
                }

            if not class_id:
                return {
                    "text": "Which class ID would you like to move your booking to?"
                }

            return {
                "tool": "request_booking_move",
                "arguments": {
                    "booking_id": booking_id.group(0).upper(),
                    "new_class_id": class_id.group(0).upper(),
                },
            }

        # Booking lookup.
        if "booking" in lower or "reservation" in lower:
            # Keep suspicious SQL input intact so it is treated as a literal ID.
            sql_markers = (";", "'", '"', "--", "drop ", "select ", "insert ")
            if any(marker in lower for marker in sql_markers):
                booking_id = text
            else:
                match = re.search(r"\bK\d+\b", text, re.IGNORECASE)
                if not match:
                    return {
                        "text": "What is your booking ID? I can look it up for you."
                    }
                booking_id = match.group(0).upper()

            return {
                "tool": "look_up_booking",
                "arguments": {"booking_id": booking_id},
            }

        # Class schedule lookup.
        if "class" in lower or "schedule" in lower:
            day_match = re.search(
                r"\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b",
                text,
                re.IGNORECASE,
            )

            if not day_match:
                return {
                    "text": "Which day would you like me to check for fitness classes?"
                }

            return {
                "tool": "classes_on",
                "arguments": {"day": day_match.group(0).capitalize()},
            }

        if "hello" in lower or "hi" in lower:
            return {
                "text": "Hello! Welcome to Northline Fitness. How can I help?"
            }

        return {
            "text": (
                "I can help you look up a booking, find classes, "
                "or request a class change."
            )
        }