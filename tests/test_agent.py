import database
from agent import SupportChatbot
from keyword_model import KeywordModel
from tools import NorthlineFitnessTool
from fake_model import FakeModel


class SilentModel:
    """A model that returns no answer, simulating Ollama being unavailable."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh Northline database."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)

    return SupportChatbot(
        "Sunny",
        "Be friendly and helpful.",
        NorthlineFitnessTool(db_file),
        model
    )


def test_agent_uses_keyword_model(tmp_path):
    """The agent should respond to a customer using the keyword model."""
    bot = make_bot(tmp_path, KeywordModel())

    reply = bot.respond("Hello")

    assert isinstance(reply, str)
    assert reply != ""
    assert "Northline" in reply


def test_agent_handles_unavailable_model(tmp_path):
    """The agent should handle a model that returns no answer."""
    bot = make_bot(tmp_path, SilentModel())

    reply = bot.respond("Hello")

    assert isinstance(reply, str)
    assert reply != ""


def test_model_chosen_lookup_answers_from_database(tmp_path):
    """The model should look up a real booking using the database."""
    model = FakeModel([
        {
            "tool": "look_up_booking",
            "arguments": {"booking_id": "K501"}
        }
    ])

    bot = make_bot(tmp_path, model)

    bot.respond("Can you look up booking K501?")

    assert "Jordan Lee" in bot.history[1]["content"]
    assert "K501" in bot.history[1]["content"]
    assert "booked" in bot.history[1]["content"]


def test_made_up_class_never_creates_change_request(tmp_path):
    """A made-up destination class must not create a change request."""
    model = FakeModel([
        {
            "tool": "request_booking_move",
            "arguments": {
                "booking_id": "K500",
                "new_class_id": "C99"
            }
        }
    ])

    bot = make_bot(tmp_path, model)

    bot.respond("Please move booking K500 to class C99.")

    requests = database.waiting_requests(bot.tools.db_file)

    assert requests == []
