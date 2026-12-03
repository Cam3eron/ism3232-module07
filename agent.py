# agent.py
# Author: Cameron McGraw


class SupportChatbot:
    """Chatbot for Northline Fitness Studio."""

    def __init__(self, name, instructions, tools, model):
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def respond(self, user_message):
        """Respond to a customer message using the selected model."""
        self.history.append({
            "role": "user",
            "content": user_message
        })

        decision = self.model.decide(
            self.instructions,
            self.history,
            self.tools.tool_list
        )

        if decision is None:
            reply = (
                "I'm having trouble responding right now. "
                "Please try again or contact a staff member."
            )

        elif "text" in decision:
            reply = decision["text"]

        elif "tool" in decision:
            result = self.tools.run(
                decision["tool"],
                decision["arguments"],
                self.history
            )

            reply = str(result)

            self.history.append({
                "role": "tool",
                "content": reply
            })

        else:
            reply = "I'm not sure how to help with that."

        self.history.append({
            "role": "assistant",
            "content": reply
        })

        return reply