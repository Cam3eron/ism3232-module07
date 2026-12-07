# agent.py
# Author: Cameron McGraw

import re


class SupportChatbot:
    """Chatbot for Northline Fitness Studio."""

    HANDOFF_WORDS = (
        "injury",
        "pain",
        "medical",
        "hurt",
        "emergency",
    )

    def __init__(self, name, instructions, tools, model):
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def needs_handoff(self, message):
        """Return True when a message needs a human."""
        words = re.findall(r"\b[\w']+\b", message.lower())
        return any(word in words for word in self.HANDOFF_WORDS)

    def respond(self, user_message):
        """Respond to a customer message using the selected model."""
        self.history.append(
            {"role": "user", "content": user_message}
        )

        # Safety handoff happens before the model sees the message.
        if self.needs_handoff(user_message):
            reply = (
                "I'm sorry you're experiencing that. "
                "I cannot provide medical advice. "
                "I'll connect you with a human agent for assistance."
            )

            self.history.append(
                {"role": "assistant", "content": reply}
            )
            return reply

        decision = self.model.decide(
            self.instructions,
            self.history,
            self.tools.tool_list,
        )

        if decision is None:
            reply = (
                "I'm having trouble responding right now. "
                "Please try again or contact a staff member."
            )

        elif "text" in decision:
            reply = decision["text"]

        elif "tool" in decision:
            tool_name = decision["tool"]
            arguments = decision["arguments"]

            result = self.tools.run(
                tool_name,
                arguments,
                self.history,
            )

            reply = str(result)

            self.history.append(
                {
                    "role": "tool",
                    "tool_name": tool_name,
                    "arguments": arguments,
                    "content": reply,
                }
            )

        else:
            reply = "I'm not sure how to help with that."

        self.history.append(
            {"role": "assistant", "content": reply}
        )

        return reply