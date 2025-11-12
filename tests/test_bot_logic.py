import sys
import os
import pytest
import re

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'chatbot')))
from chatbot.bot_logic import SimpleRuleBot


def test_greeting_contains_name():
    bot = SimpleRuleBot(user_name="Alice")
    resp = bot.get_response("hello!")
    assert "Alice" in resp and "Hello" in resp


def test_help_contains_keywords():
    bot = SimpleRuleBot()
    resp = bot.get_response("help")
    assert "I can answer" in resp and "Try:" in resp


def test_time_format():
    bot = SimpleRuleBot()
    resp = bot.get_response("time")
    assert re.search(r"\b\d{2}:\d{2}:\d{2}\b", resp)


def test_date_or_now_format():
    bot = SimpleRuleBot()
    resp = bot.get_response("now")
    assert re.search(r"\d{4}-\d{2}-\d{2}", resp) and re.search(r"\d{2}:\d{2}:\d{2}", resp)


def test_calc_simple_expression():
    bot = SimpleRuleBot()
    resp = bot.get_response("calc 2+3*4")
    assert resp == "14"


def test_calc_invalid_expression():
    bot = SimpleRuleBot()
    resp = bot.get_response("calc 2+*3")
    assert "Error" in resp


def test_reverse_text():
    bot = SimpleRuleBot()
    resp = bot.get_response("reverse hello")
    assert resp == "olleh"


def test_uppercase_text():
    bot = SimpleRuleBot()
    resp = bot.get_response("upper hello world")
    assert resp == "HELLO WORLD"


def test_choose_option():
    bot = SimpleRuleBot()
    resp = bot.get_response("choose a | b | c")
    assert resp in ["a", "b", "c"]


def test_notes_add_and_list():
    bot = SimpleRuleBot()
    bot.get_response("note add First note")
    bot.get_response("note add Second note")
    resp = bot.get_response("note list")
    assert "First note" in resp and "Second note" in resp


def test_notes_clear():
    bot = SimpleRuleBot()
    bot.get_response("note add Note to clear")
    resp = bot.get_response("note clear")
    assert "Cleared" in resp


def test_uuid_generation():
    bot = SimpleRuleBot()
    resp = bot.get_response("uuid 3")
    assert len(resp.splitlines()) == 3
    assert len(resp.splitlines()[0]) == 36


def test_joke():
    bot = SimpleRuleBot()
    resp = bot.get_response("joke")
    assert "Why" in resp


def test_roll_dice():
    bot = SimpleRuleBot()
    resp = bot.get_response("roll d6")
    assert re.match(r"\d+d6: \d+", resp)


@pytest.mark.parametrize("input_text, expected_output", [
    ("echo hello", "hello"),
    ("reverse hello", "olleh"),
    ("upper hello", "HELLO"),
    ("lower HELLO", "hello"),
    ("title hello world", "Hello World")
])
def test_string_commands(input_text, expected_output):
    bot = SimpleRuleBot()
    resp = bot.get_response(input_text)
    assert resp == expected_output
