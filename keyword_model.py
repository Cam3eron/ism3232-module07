# keyword_model.py
# Author: Cameron McGraw


class KeywordModel:
    """A stand-in model that decides with keyword rules. It needs no AI."""

    def decide(self, instructions, history, tools):
        """Return a reply or tool request based on the last message."""

        if not history:
            return {"text": "How can I help you with Northline Fitness?"}

        last = history[-1]

        if last["role"] == "tool":
            return {"text": last["content"]}

        text = last["content"].lower()

        if "booking" in text or "reservation" in text:
            return {
                "tool": "look_up_booking",
                "arguments": {"booking_id": last["content"]}
            }

        if "class" in text or "schedule" in text:
            return {
                "tool": "classes_on",
                "arguments": {"day": last["content"]}
            }

        if "move" in text or "switch" in text:
            return {
                "tool": "request_booking_move",
                "arguments": {
                    "booking_id": last["content"],
                    "new_class_id": last["content"]
                }
            }

        if "request" in text or "approval" in text:
            return {
                "tool": "check_request",
                "arguments": {"request_id": last["content"]}
            }

        if "hello" in text or "hi" in text:
            return {
                "text": "Hello! Welcome to Northline Fitness. How can I help?"
            }

        return {
            "text": (
                "I can help you look up a booking, find classes, "
                "request a class change, or check a change request."
            )
        }