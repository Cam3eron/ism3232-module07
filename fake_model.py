# fake_model.py
# Author: Cameron McGraw


class FakeModel:
    """A model that returns predefined decisions for testing."""

    def __init__(self, decisions):
        self.decisions = decisions

    def decide(self, instructions, history, tools):
        """Return the next predefined decision."""
        if self.decisions:
            return self.decisions.pop(0)

        return {"text": "I'm not sure how to help with that."}
