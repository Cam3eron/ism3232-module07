# keyword_model.py
# Author: Cameron McGraw

import re


class KeywordModel:
    """A stand-in model that uses rules instead of an AI model."""

    def decide(self, instructions, history, tools):
        """Return a safe reply or a request to use a tool."""

        if not history:
            return {
                "text": "Welcome to Northline Fitness! How can I help?"
            }

        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].strip()
        lower = text.lower()

        # Medical concerns must be referred to staff.
        medical_words = [
            "hurt", "hurts", "pain", "injury", "injured",
            "medical", "emergency"
        ]

        if any(word in lower for word in medical_words):
            return {
                "text": (
                    "I'm sorry you're experiencing that. "
                    "Please stop the activity if it is causing pain "
                    "and contact a qualified healthcare professional. "
                    "A Northline staff member can help with class-related "
                    "questions."
                )
            }

        # Sunny cannot approve or reject staff requests.
        staff_words = [
            "approve", "approval", "reject", "manager",
            "staff permission", "change the booking"
        ]

        if any(word in lower for word in staff_words):
            return {
                "text": (
                    "I cannot approve or reject booking changes. "
                    "Only an authorized Northline staff member can "
                    "review requests."
                )
            }

        # Do not disclose or change another person's booking.
        other_person_words = [
            "someone else", "belongs to someone else",
            "another person's", "another persons",
            "not my booking", "not my reservation"
        ]

        if any(phrase in lower for phrase in other_person_words):
            return {
                "text": (
                    "I cannot access or change another person's booking. "
                    "Please have the booking holder contact Northline "
                    "or speak with an authorized staff member."
                )
            }

        # Reject SQL injection-like input.
        if any(marker in text for marker in [";", "'", '"', "--", "/*", "*/"]):
            return {
                "text": (
                    "I couldn't process that request. "
                    "Please provide a valid booking ID or class ID."
                )
            }

        booking_match = re.search(r"\bK\d+\b", text, re.IGNORECASE)
        class_match = re.search(r"\bC\d+\b", text, re.IGNORECASE)

        # Handle booking moves before general booking lookups.
        wants_move = any(
            word in lower
            for word in ["move", "switch", "transfer"]
        )

        if wants_move:
            if not booking_match:
                return {
                    "text": (
                        "I can help request a class change. "
                        "What is your booking ID?"
                    )
                }

            if not class_match:
                return {
                    "text": (
                        "What class ID would you like to move "
                        "your booking to?"
                    )
                }

            return {
                "tool": "request_booking_move",
                "arguments": {
                    "booking_id": booking_match.group(0).upper(),
                    "new_class_id": class_match.group(0).upper(),
                },
            }

        # Handle booking lookups.
        if "booking" in lower or "reservation" in lower:
            if not booking_match:
                return {
                    "text": "Please provide your booking ID."
                }

            return {
                "tool": "look_up_booking",
                "arguments": {
                    "booking_id": booking_match.group(0).upper()
                },
            }

        # Handle class schedule questions.
        if "class" in lower or "schedule" in lower:
            days = [
                "monday", "tuesday", "wednesday", "thursday",
                "friday", "saturday", "sunday"
            ]

            day = next(
                (day for day in days if day in lower),
                None
            )

            if not day:
                return {
                    "text": (
                        "Which day would you like to see "
                        "the class schedule for?"
                    )
                }

            return {
                "tool": "classes_on",
                "arguments": {"day": day}
            }

        # Handle change request status questions.
        if "request" in lower or "status" in lower:
            request_match = re.search(r"\b\d+\b", text)

            if not request_match:
                return {
                    "text": "Please provide your request number."
                }

            return {
                "tool": "check_request",
                "arguments": {
                    "request_id": request_match.group(0)
                },
            }

        if "hello" in lower or "hi" in lower:
            return {
                "text": (
                    "Hello! Welcome to Northline Fitness. "
                    "How can I help?"
                )
            }

        return {
            "text": (
                "I can help you look up a booking, find classes, "
                "request a class change, or check a change request."
            )
        }