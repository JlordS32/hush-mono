import sys

import uharfbuzz

# █ marks what must be hidden; the character it covers is given in the second column
CASES = [
    ("OPENAI_API_KEY=", "sk-proj-EXAMPLEEXAMPLEEXAMPLE1234", ""),
    ("github: ghp_", "EXAMPLEEXAMPLEEXAMPLEEXAMPLE1234", ""),
    ('id = "AKIA', "EXAMPLEEXAMPLE12", '"'),
    ("key sk-", "abcdefghij1234567890abcd", ""),
    ("jwt eyJ", "hbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.abc-def", ""),
    ("https://hooks.slack.com/services/", "T000/B000/EXAMPLEEXAMPLE", ""),
    ("Authorization: Bearer ", "abcdefghijklmnopqrstuvwxyz", ""),
    ("DB_PASSWORD=", "hunter2", " # note"),
    ("SECRET_KEY=", "a(b)c,d<e>", ""),
    ("password=", "correct", " horse"),
    ("password: ", "hunter2", ""),
    ("password:\u00a0", "hunter2", ""),
    ("x-api-key: ", "abc123", ""),
    ('const password = "', "correct horse battery", '";'),
    ('{"token": "', "abc123", '", "next": "visible"}'),
    ("postgres://", "bob:hunter2", "@db.example.com/app"),
    ("redis://", ":p4ss", "@cache:6379/0"),
]
VISIBLE = [
    "const token = getToken();", "if (token == other) return token;", "token==other", "foo(token=token)",
    "{ token: config.token, x }", "token: string;", "http://localhost:3000/a@b", "see https://unpkg.com/react@18",
    "bob@example.com", "make a task-list and risk-assessment-for-everyone-here", '<div class="sk-folding-cube-wrapper">',
    "ghp_ and AKIA alone", "PWD=/home/me", "a || b | c",
]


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
