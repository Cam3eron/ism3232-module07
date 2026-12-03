from ollama import chat
from ollama import ResponseError

MAX_MESSAGES = 20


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
            tools=tools
        )
    except ConnectionError:
        return None
    except ResponseError:
        return None

    if response.message.tool_calls:
        call = response.message.tool_calls[0]
        return {
            "tool": call.function.name,
            "arguments": call.function.arguments
        }

    return {"text": response.message.content}