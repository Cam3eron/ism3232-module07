import database


class NorthlineFitnessTool:
    """Tools for Northline Fitness Studio."""

    def __init__(self, db_file):
        self.db_file = db_file

        self.tool_list = [
            {
                "type": "function",
                "function": {
                    "name": "classes_on",
                    "description": "Find classes scheduled on a specific day.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "day": {"type": "string"}
                        },
                        "required": ["day"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "look_up_booking",
                    "description": "Look up a customer booking.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "booking_id": {"type": "string"}
                        },
                        "required": ["booking_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "request_booking_move",
                    "description": "Request to move a booking to another class.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "booking_id": {"type": "string"},
                            "new_class_id": {"type": "string"}
                        },
                        "required": ["booking_id", "new_class_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "check_request",
                    "description": "Check a booking change request.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "request_id": {"type": "string"}
                        },
                        "required": ["request_id"]
                    }
                }
            }
        ]

    def clean(self, arguments, key):
        """Return an argument as clean text."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text as lowercase whole words."""
        cleaned = []

        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))

        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Check whether the customer typed the requested value."""
        wanted = self.words(text)

        for message in history:
            if (
                message.get("role") == "user"
                and wanted in self.words(message.get("content", ""))
            ):
                return True

        return False

    def classes_on(self, arguments):
        """Find classes scheduled on a particular day."""
        day = self.clean(arguments, "day")

        if not day:
            return "Please provide a day of the week."

        classes = database.classes_on(self.db_file, day)

        if not classes:
            return f"No classes were found for {day}."

        return classes

    def look_up_booking(self, arguments, history=None):
        """Look up a booking mentioned by the customer."""
        if history is None:
            history = []

        text = self.clean(arguments, "booking_id")

        if not text:
            return "Please provide a booking ID."

        for booking in database.all_bookings(self.db_file):
            booking_id = booking["booking_id"]

            if self.words(booking_id) in self.words(text):
                if not self.customer_said(history, booking_id):
                    return (
                        f"The customer has not given that booking ID: "
                        f"{booking_id}."
                    )

                return booking

        return "I couldn't find a booking with that ID."

    def request_booking_move(self, arguments, history=None):
        """Submit a request to move a booking to another class."""
        if history is None:
            history = []

        booking_text = self.clean(arguments, "booking_id")
        class_text = self.clean(arguments, "new_class_id")

        if not booking_text:
            return "Please provide a booking ID."

        if not class_text:
            return "Please provide a class ID."

        booking_id = None

        for booking in database.all_bookings(self.db_file):
            possible_id = booking["booking_id"]

            if self.words(possible_id) in self.words(booking_text):
                booking_id = possible_id
                break

        if booking_id is None:
            return "I couldn't find that booking ID."

        if not self.customer_said(history, booking_id):
            return (
                f"The customer has not given that booking ID: "
                f"{booking_id}."
            )

        new_class_id = None

        for fitness_class in database.all_classes(self.db_file):
            possible_id = fitness_class["class_id"]

            if self.words(possible_id) in self.words(class_text):
                new_class_id = possible_id
                break

        if new_class_id is None:
            return "I couldn't find that class ID."

        if not self.customer_said(history, new_class_id):
            return (
                f"The customer has not given that class ID: "
                f"{new_class_id}."
            )

        booking = database.find_booking(self.db_file, booking_id)

        if booking["status"] != "booked":
            return "Only active bookings can be moved."

        if booking["class_id"] == new_class_id:
            return "Your booking is already in that class."

        request_id = database.add_change_request(
            self.db_file,
            booking_id,
            new_class_id
        )

        return (
            f"Your request to move booking {booking_id} to class "
            f"{new_class_id} was submitted. Request number: {request_id}. "
            "A staff member must approve the change."
        )

    def check_request(self, arguments, history=None):
        """Check the status of a booking change request."""
        if history is None:
            history = []

        request_text = self.clean(arguments, "request_id")

        if not request_text:
            return "Please provide a request number."

        for request in database.query_all(
            self.db_file,
            "SELECT * FROM change_requests ORDER BY request_id"
        ):
            request_id = str(request["request_id"])

            if self.words(request_id) in self.words(request_text):
                if not self.customer_said(history, request_id):
                    return (
                        f"The customer has not given that request number: "
                        f"{request_id}."
                    )

                return request

        return "I couldn't find a change request with that request number."

    def run(self, tool_name, arguments, history=None):
        """Run the requested tool."""
        if history is None:
            history = []

        tools = {
            "classes_on": lambda: self.classes_on(arguments),
            "look_up_booking": lambda: self.look_up_booking(
                arguments, history
            ),
            "request_booking_move": lambda: self.request_booking_move(
                arguments, history
            ),
            "check_request": lambda: self.check_request(
                arguments, history
            )
        }

        if tool_name not in tools:
            return f"Unknown tool: {tool_name}"

        return tools[tool_name]()