import json


def extract_json(text):
    text = text.strip()
    brace_index = text.find("{")
    bracket_index = text.find("[")

    if brace_index == -1 and bracket_index == -1:
        return text

    if brace_index == -1:
        start = bracket_index
    elif bracket_index == -1:
        start = brace_index
    else:
        start = min(brace_index, bracket_index)

    end = max(text.rfind("}"), text.rfind("]"))

    if end == -1 or end < start:
        return text

    return text[start:end + 1]


def parse_outline(raw_text):
    try:
        data = json.loads(extract_json(str(raw_text)))
        sections = []
        for item in data:
            sections.append(
                {
                    "heading": item["heading"],
                    "key_points": item.get("key_points", []),
                    "research_notes": None,
                }
            )
        if sections:
            return sections
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        pass

    return [
        {
            "heading": "Overview",
            "key_points": [str(raw_text)[:200]],
            "research_notes": None,
        }
    ]


def parse_review(raw_text):
    try:
        data = json.loads(extract_json(str(raw_text)))
        return bool(data.get("approved", False)), data.get("feedback", "")
    except (json.JSONDecodeError, AttributeError, TypeError):
        return True, ""


def format_outline_for_prompt(outline):
    lines = []
    for section in outline:
        lines.append(f"## {section['heading']}")
        for point in section.get("key_points", []):
            lines.append(f"- {point}")
        if section.get("research_notes"):
            lines.append(f"Research notes:\n{section['research_notes']}")
        lines.append("")
    return "\n".join(lines)
