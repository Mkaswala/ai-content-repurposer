import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.prompts import ALL_FORMATS, FORMATS_BY_KEY, Tone, build_messages


def test_all_formats_have_unique_keys():
    keys = [f.key for f in ALL_FORMATS]
    assert len(keys) == len(set(keys))


def test_formats_by_key_lookup_matches_all_formats():
    assert set(FORMATS_BY_KEY.keys()) == {f.key for f in ALL_FORMATS}


def test_build_messages_returns_system_and_user_roles():
    fmt = ALL_FORMATS[0]
    messages = build_messages(fmt, "Some source content.", Tone.CASUAL)
    roles = [m["role"] for m in messages]
    assert roles == ["system", "user"]


def test_build_messages_injects_content_into_user_prompt():
    fmt = ALL_FORMATS[0]
    messages = build_messages(fmt, "UNIQUE_MARKER_TEXT", Tone.PROFESSIONAL)
    user_message = messages[1]["content"]
    assert "UNIQUE_MARKER_TEXT" in user_message


def test_build_messages_injects_tone_into_system_prompt():
    fmt = ALL_FORMATS[0]
    messages = build_messages(fmt, "content", Tone.WITTY)
    system_message = messages[0]["content"]
    assert "witty" in system_message.lower()


def test_twitter_thread_system_prompt_specifies_character_limit():
    fmt = FORMATS_BY_KEY["twitter_thread"]
    messages = build_messages(fmt, "content", Tone.CASUAL)
    assert "280" in messages[0]["content"]
