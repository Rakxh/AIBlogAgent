from src.utils import extract_json, parse_outline, parse_review, format_outline_for_prompt


def test_extract_json_object():
    text = 'Here is the result: {"approved": true, "feedback": ""} thanks'
    assert extract_json(text) == '{"approved": true, "feedback": ""}'


def test_extract_json_list():
    text = 'Sure, here you go:\n[{"heading": "Intro", "key_points": ["a", "b"]}]\nLet me know.'
    assert extract_json(text) == '[{"heading": "Intro", "key_points": ["a", "b"]}]'


def test_extract_json_no_json():
    text = "no json here"
    assert extract_json(text) == "no json here"


def test_parse_outline_valid_json():
    raw = '[{"heading": "Intro", "key_points": ["a", "b"]}, {"heading": "Body", "key_points": ["c"]}]'
    sections = parse_outline(raw)
    assert len(sections) == 2
    assert sections[0]["heading"] == "Intro"
    assert sections[0]["key_points"] == ["a", "b"]
    assert sections[0]["research_notes"] is None


def test_parse_outline_invalid_json_falls_back():
    raw = "I could not produce structured output, sorry."
    sections = parse_outline(raw)
    assert len(sections) == 1
    assert sections[0]["heading"] == "Overview"


def test_parse_review_approved():
    raw = '{"approved": true, "feedback": ""}'
    approved, feedback = parse_review(raw)
    assert approved is True
    assert feedback == ""


def test_parse_review_needs_revision():
    raw = '{"approved": false, "feedback": "Add more detail to the conclusion."}'
    approved, feedback = parse_review(raw)
    assert approved is False
    assert "conclusion" in feedback


def test_parse_review_invalid_defaults_to_approved():
    raw = "not valid json at all"
    approved, feedback = parse_review(raw)
    assert approved is True
    assert feedback == ""


def test_format_outline_for_prompt():
    outline = [
        {"heading": "Intro", "key_points": ["a", "b"], "research_notes": "some notes"},
        {"heading": "Body", "key_points": ["c"], "research_notes": None},
    ]
    formatted = format_outline_for_prompt(outline)
    assert "## Intro" in formatted
    assert "- a" in formatted
    assert "some notes" in formatted
    assert "## Body" in formatted
