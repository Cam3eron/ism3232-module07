from ollama import chat
from ollama import ResponseError

MAX_MESSAGES = 20


class OllamaModel:
    """Connect to the local Ollama model."""

    def __init__(self, model_name):
        self.model_name = model_name

    def decide(self, instructions, history, tools):
        """Send the conversation and tools. Return a reply or tool request."""
        messages = [{"role": "system", "content": instructions}]

        for message in history[-MAX_MESSAGES:]:
            if message["role"] == "tool":
                messages = messages + self.tool_messages(message)
            else:
                messages.append(message)

        try:
            response = chat(
                model=self.model_name,
                messages=messages,
                tools=tools,
            )
            return response

        except ResponseError as error:
            print(error)
            return None

    def reply(self, instructions, history):
        """Send a simple conversation to Ollama and return its text response."""
        messages = [{"role": "system", "content": instructions}]
        messages.extend(history[-MAX_MESSAGES:])

        try:
            response = chat(
                model=self.model_name,
                messages=messages,
            )
            return response["message"]["content"]

        except ResponseError as error:
            print(error)
            return None