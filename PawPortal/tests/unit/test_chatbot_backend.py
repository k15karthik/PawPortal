import pytest
from chatbot_backend import ChatBot

def test_greeting():
    bot = ChatBot()
    reply = bot.get_reply("hello")
    assert "Hi there" in reply

def test_event_question():
    bot = ChatBot()
    reply = bot.get_reply("Tell me about events")
    assert "events" in reply.lower()

def test_todays_events_without_api():
    bot = ChatBot()
    reply = bot.get_reply("What's on today's schedule?")
    assert "you can view today's events in the calendar screen." in reply.lower()

def test_schedule_without_api():
    bot = ChatBot()
    reply = bot.get_reply("Show me the schedule")
    assert "schedule" in reply.lower()

def test_animal_info_without_api():
    bot = ChatBot()
    reply = bot.get_reply("animal info please")
    assert "animal" in reply.lower()

def test_staff_question():
    bot = ChatBot()
    reply = bot.get_reply("staff")
    assert "staff" in reply.lower()

def test_help_request():
    bot = ChatBot()
    reply = bot.get_reply("help")
    assert "I can help you" in reply

def test_goodbye():
    bot = ChatBot()
    reply = bot.get_reply("bye")
    assert "goodbye" in reply.lower()

def test_unknown_phrase():
    bot = ChatBot()
    reply = bot.get_reply("Hooplahhhhhh")
    assert "not sure" in reply.lower()

