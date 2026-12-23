import json
import sys
from pathlib import Path

import uharfbuzz

# Hidden cases are split in three: the middle part must turn into bars
cases = json.loads(Path("cases.json").read_text())
CASES, VISIBLE = cases["hidden"], cases["visible"]


def load(style):
    blob = uharfbuzz.Blob.from_file_path(f"fonts/HushMono-{style}.ttf")
    return uharfbuzz.Font(uharfbuzz.Face(blob))


def draw(font, text, features):
    buffer = uharfbuzz.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    uharfbuzz.shape(font, buffer, features)
    names = [font.glyph_to_string(info.codepoint) for info in buffer.glyph_infos]
    assert len(names) == len(text) and not any(name.endswith(".marked") for name in names), text
    return "".join("█" if name.startswith("hidden") else char for name, char in zip(names, text))


failures = 0
for style in ("Regular", "Bold"):
    font = load(style)
    for features in ({}, {"calt": False, "liga": False}):
        wanted = [(a + b + c, a + "█" * len(b) + c) for a, b, c in CASES] + [(text, text) for text in VISIBLE]
        for text, expected in wanted:
            drawn = draw(font, text, features)
            if drawn != expected:
                failures += 1
                print(f"{style} {features}\n  text:     {text}\n  expected: {expected}\n  drawn:    {drawn}")
print("failed" if failures else "passed")
sys.exit(failures > 0)
