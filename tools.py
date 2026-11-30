def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False


def classes_on(self, arguments):
        """Find all Northline classes scheduled on the requested day.

        Args:
            arguments: A dictionary containing the day to search for.
        """
        day = self.clean(arguments, "day")

        if not day:
            return "Please provide a day of the week."

        classes = database.classes_on(self.db_file, day)

        if not classes:
            return f"No classes were found for {day}."

        return classes

def look_up_booking(self, arguments):
        """Look up a booking ID found in the customer's message.

        Args:
            arguments: A dictionary containing the customer's message or booking ID.
        """
        text = self.clean(arguments, "booking_id")
        message_words = self.words(text)

        for booking in database.all_bookings(self.db_file):
            booking_id = booking["booking_id"]

            if self.words(booking_id) in message_words:
                return booking

        return "I couldn't find a booking with that ID."

def request_booking_move(self, arguments):
        """Submit a request to move a booking to another Northline class.

        Args:
            arguments: A dictionary containing the booking ID and requested class ID.
        """
        booking_text = self.clean(arguments, "booking_id")
        class_text = self.clean(arguments, "new_class_id")

        booking_words = self.words(booking_text)
        class_words = self.words(class_text)

        booking_id = None

        for booking in database.all_bookings(self.db_file):
            if self.words(booking["booking_id"]) in booking_words:
                booking_id = booking["booking_id"]
                break

        new_class_id = None

        for fitness_class in database.all_classes(self.db_file):
            if self.words(fitness_class["class_id"]) in class_words:
                new_class_id = fitness_class["class_id"]
                break

        if booking_id is None:
            return "I couldn't find that booking ID."

        booking = database.find_booking(self.db_file, booking_id)

        if booking["status"] != "booked":
            return "Only active bookings can be moved."

        if new_class_id is None:
            return "I couldn't find that class ID."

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

def check_request(self, arguments):
        """Check the status of a Northline class change request.

        Args:
            arguments: A dictionary containing the request ID or the customer's message.
        """
        request_text = self.clean(arguments, "request_id")
        request_words = self.words(request_text)

        for request in database.query_all(
            self.db_file,
            "SELECT * FROM change_requests ORDER BY request_id"
        ):
            request_id = str(request["request_id"])

            if self.words(request_id) in request_words:
                return request

        return "I couldn't find a change request with that request number."

def run(self, tool_name, arguments):
        """Run the requested tool and return its result."""
        tools = {
            "classes_on": self.classes_on,
            "look_up_booking": self.look_up_booking,
            "request_booking_move": self.request_booking_move,
            "check_request": self.check_request
        }

        if tool_name not in tools:
            return f"Unknown tool: {tool_name}"

        return tools[tool_name](arguments)