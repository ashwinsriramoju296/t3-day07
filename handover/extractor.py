"""Rule-based extraction of shift-handover changes from plain-text notes."""

from pathlib import Path

CATEGORIES = ["Equipment", "Flights", "Incidents", "Staffing", "Weather", "Open items", "Other"]

_CATEGORY_KEYWORDS = {
    "equipment": "Equipment",
    "asset": "Equipment",
    "assets": "Equipment",
    "flight": "Flights",
    "flights": "Flights",
    "operation": "Flights",
    "operations": "Flights",
    "incident": "Incidents",
    "incidents": "Incidents",
    "safety": "Incidents",
    "staff": "Staffing",
    "staffing": "Staffing",
    "personnel": "Staffing",
    "weather": "Weather",
    "condition": "Weather",
    "conditions": "Weather",
    "note": "Other",
    "notes": "Other",
    "open item": "Open items",
    "open items": "Open items",
    "action": "Open items",
    "actions": "Open items",
    "action item": "Open items",
    "action items": "Open items",
}


def _normalize_category(header):
    h = header.strip().lower()
    # exact match first
    if h in _CATEGORY_KEYWORDS:
        return _CATEGORY_KEYWORDS[h]
    # substring match
    for key, val in _CATEGORY_KEYWORDS.items():
        if key in h:
            return val
    return None


def _read_notes(in_dir):
    in_dir = Path(in_dir)
    if not in_dir.exists() or not in_dir.is_dir():
        return []
    files = sorted([f for f in in_dir.iterdir() if f.is_file()])
    notes = []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            text = ""
        notes.append((f.name, text))
    return notes


def parse_note(text):
    """Return list of (category, item_text) extracted from one note."""
    items = []
    current_cat = "Other"
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        # Section header: a line ending with ':' that is not a bullet.
        if line.endswith(":") and not line.startswith("-") and not line.startswith("*"):
            header = line[:-1].strip()
            cat = _normalize_category(header)
            if cat is not None:
                current_cat = cat
            # Treat any colon-ending line as a header: skip it.
            continue
        # Bullet item.
        if line.startswith("- ") or line.startswith("* "):
            item = line[2:].strip()
            if item:
                items.append((current_cat, item))
            continue
        # Numbered item.
        if len(line) > 2 and line[0].isdigit() and ". " in line[:4]:
            item = line.split(". ", 1)[-1].strip()
            if item:
                items.append((current_cat, item))
            continue
    return items


def build_brief(in_dir):
    notes = _read_notes(in_dir)
    if not notes:
        return "# Shift Handover Brief\n\nNo shift notes found in input folder.\n"

    all_items = []
    for name, text in notes:
        for cat, item in parse_note(text):
            all_items.append((cat, item, name))

    lines = []
    lines.append("# Shift Handover Brief")
    lines.append("")
    lines.append("Source notes: " + str(len(notes)))
    lines.append("")

    if not all_items:
        lines.append("No changes recorded in the provided notes.")
        lines.append("")
        return "\n".join(lines)

    by_cat = {c: [] for c in CATEGORIES}
    for cat, item, src in all_items:
        by_cat.setdefault(cat, []).append((item, src))

    for c in CATEGORIES:
        if by_cat.get(c):
            lines.append("## " + c)
            lines.append("")
            for item, src in by_cat[c]:
                lines.append("- " + item + " (source: " + src + ")")
            lines.append("")

    return "\n".join(lines)
