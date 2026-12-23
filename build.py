import json
import string
from copy import deepcopy
from pathlib import Path

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

FAMILY = "Hush Mono"
VERSION = "1.300"

# prefix, how many secret characters must follow before it counts as a key
KEY_FORMATS = [
    ("sk-proj-", 16), ("sk-svcacct-", 16), ("sk-admin-", 16),  # OpenAI
    ("sk-ant-", 16),  # Anthropic
    ("sk-or-", 16),  # OpenRouter
    ("sk_live_", 10), ("sk_test_", 10), ("rk_live_", 10), ("rk_test_", 10), ("whsec_", 16),  # Stripe
    ("ghp_", 16), ("gho_", 16), ("ghu_", 16), ("ghs_", 16), ("ghr_", 16), ("github_pat_", 16),  # GitHub
    ("glpat-", 16), ("gldt-", 16),  # GitLab
    ("AKIA", 16), ("ASIA", 16),  # AWS
    ("AIza", 16), ("GOCSPX-", 16),  # Google
    ("xoxb-", 12), ("xoxp-", 12), ("xoxa-", 12), ("xoxe-", 12), ("xapp-", 12),  # Slack
    ("hooks.slack.com/services/", 16),
    ("SG.", 20),  # SendGrid
    ("npm_", 20), ("pypi-", 40), ("hf_", 20), ("dapi", 32),
    ("dop_v1_", 16), ("doo_v1_", 16), ("dor_v1_", 16),  # DigitalOcean
    ("shpat_", 16), ("shpca_", 16), ("shppa_", 16), ("shpss_", 16),  # Shopify
    ("lin_api_", 16), ("ntn_", 16), ("pplx-", 16), ("glsa_", 16), ("glc_", 16),
    ("sntryu_", 16), ("sntrys_", 16), ("pscale_tkn_", 16), ("pscale_pw_", 16),
    ("eyJ", 24),  # JSON web tokens
]
# matched without hyphens, because "sk-" also starts ordinary CSS class names
PLAIN_KEY_FORMATS = [("sk-", 20)]

SECRET_NAMES = [
    "password", "passwd", "passphrase", "secret", "token",
    "api_key", "apikey", "access_key", "accesskey", "secret_key", "secretkey", "private_key", "privatekey",
]
CAPITALS_ONLY_NAMES = ["_KEY", "_PASS", "_PWD"]

WORD = string.ascii_letters + string.digits + "-_"
VALUE = WORD + "+/=.!@#$%^&*:?~|"
VALUE_START = "".join(c for c in VALUE if c not in "=:")
CODE_ENDS = ",;()[]{}"
ASCII = "".join(map(chr, range(0x20, 0x7F)))
HIDEABLE = VALUE + CODE_ENDS + "<>\\"


class Rules:
    def __init__(self, cmap):
        self.cmap = cmap
        both_spaces = dict.fromkeys([cmap[0x20], cmap.get(0xA0, cmap[0x20])])
        # VS Code's editor draws spaces as U+00A0
        self.space = "[%s]" % " ".join([*both_spaces, *(name + ".marked" for name in both_spaces)])

    def glyph(self, char):
        return self.cmap[ord(char)]

    def marked(self, char):
        return self.glyph(char) + ".marked"

    def one_of(self, chars, marked=False):
        names = [self.glyph(c) for c in chars]
        if marked:
            names += [self.marked(c) for c in chars]
        return "[%s]" % " ".join(names)

    def spell(self, text, any_case=False):
        parts = []
        for c in text:
            options = "_-" if any_case and c == "_" else c
            if any_case and c.isalpha():
                options = c.lower() + c.upper()
            parts.append(self.one_of(options, marked=True))
        return " ".join(parts)

    def known_keys(self):
        word = self.one_of(WORD, marked=True)
        alnum = string.ascii_letters + string.digits
        formats = [(p, n, VALUE) for p, n in KEY_FORMATS] + [(p, n, alnum) for p, n in PLAIN_KEY_FORMATS]
        for prefix, length, chars in formats:
            value = self.one_of(chars, marked=True)
            before = self.spell(prefix)
            yield f"ignore sub {word} {before} {value}';"
            yield f"sub {before} {value}' lookup HIDE {' '.join([value] * (length - 1))};"
        value = self.one_of(VALUE, marked=True)
        yield f"sub {self.spell('bearer', any_case=True)} {self.space} {value}' lookup HIDE {' '.join([value] * 19)};"

    def named_secrets(self):
        anything = self.one_of(HIDEABLE, marked=True)
        start = self.one_of([c for c in HIDEABLE if c not in "=:"], marked=True)
        unmarked_start = self.one_of(VALUE_START)
        equals, colon = self.one_of("=", marked=True), self.one_of(":", marked=True)
        either, quote, space = self.one_of("=:", marked=True), self.one_of("\"'`"), self.space
        quoted = [
            f"{either} {quote}", f"{either} {space} {quote}", f"{space} {either} {space} {quote}",
            f"{quote} {either} {quote}", f"{quote} {either} {space} {quote}",
        ]
        for name in SECRET_NAMES:
            lower, upper = self.spell(name, any_case=True), self.spell(name.upper())
            for gap in quoted:
                yield f"sub {lower} {gap} {anything}' lookup HIDE_QUOTED;"
            yield f"sub {upper} {equals} {start}' lookup HIDE;"
            for gap in (equals, f"{colon} {space}"):
                yield f"sub {lower} {gap} {unmarked_start}' lookup HIDE;"
        for name in CAPITALS_ONLY_NAMES:
            yield f"sub {self.spell(name)} {equals} {start}' lookup HIDE;"
            yield f"sub {self.spell(name)} {equals} {quote} {anything}' lookup HIDE_QUOTED;"

    def terminal_joins(self):
        """Tell xterm.js which text to draw in one piece.

        Terminals built on it, such as the one in VS Code, draw character by character, which hides
        nothing. Their ligature support reads calt only, so these rules find every line that may hold
        a secret and mark all of it. Each rule sits in its own lookup because the ligature reader runs
        out of memory when it merges large rules. The hiding itself happens in ccmp.
        """
        value = self.one_of(VALUE, marked=True)
        start = self.one_of(HIDEABLE, marked=True)
        quote, space = self.one_of("\"'`", marked=True), self.space
        equals, colon = self.one_of("=", marked=True), self.one_of(":", marked=True)
        either = self.one_of("=:", marked=True)
        for prefix, length in KEY_FORMATS + PLAIN_KEY_FORMATS:
            yield f"sub {self.spell(prefix)}' lookup MARK {' '.join([value] * length)};"
        yield f"sub {self.spell('bearer', any_case=True)} {space}' lookup MARK {' '.join([value] * 20)};"
        gaps = [f"{either} {quote}'", f"{either} {space} {quote}'", f"{space} {either} {space} {quote}'",
                f"{quote} {either} {quote}'", f"{quote} {either} {space} {quote}'", f"{equals}'", f"{colon} {space}'"]
        for name in SECRET_NAMES:
            for gap in gaps:
                yield f"sub {self.spell(name, any_case=True)} {gap} lookup MARK {start};"
        for name in CAPITALS_ONLY_NAMES:
            yield f"sub {self.spell(name)} {equals}' lookup MARK {start};"
            yield f"sub {self.spell(name)} {equals} {quote}' lookup MARK {start};"
        yield f"sub {self.spell('://')}' lookup MARK {start};"

    def source(self):
        plain = self.one_of(VALUE)
        marked = "[%s]" % " ".join(self.marked(c) for c in VALUE)
        address = "".join(c for c in VALUE if c not in "/@")
        address_plain = self.one_of(address)
        address_marked = "[%s]" % " ".join(self.marked(c) for c in address)
        quotable = f"[{self.one_of(HIDEABLE, marked=True)[1:-1]} {self.space[1:-1]}]"
        lines = [
            "languagesystem DFLT dflt;", "languagesystem latn dflt;",
            f"lookup HIDE {{ sub {self.one_of(HIDEABLE, marked=True)} by hidden; }} HIDE;",
            f"lookup HIDE_QUOTED {{ sub {quotable} by hidden.quoted; }} HIDE_QUOTED;",
            # "token: getToken()," is code, "password: hunter2" is a value: mark text that runs into code
            "lookup MARK_CODE {",
            f"rsub {plain}' [{self.one_of(CODE_ENDS)[1:-1]} {marked[1:-1]}] by {marked};",
            "} MARK_CODE;",
            "lookup HIDE_SECRETS {", *self.known_keys(), *self.named_secrets(),
            f"sub hidden {self.one_of(HIDEABLE, marked=True)}' lookup HIDE;",
            f"sub hidden.quoted {quotable}' lookup HIDE_QUOTED;",
            "} HIDE_SECRETS;",
            "lookup UNMARK_CODE { sub %s by %s; } UNMARK_CODE;" % (marked, plain),
            # postgres://user:password@host: mark text that runs into "@", hide it after "://"
            "lookup MARK_LOGIN {",
            f"rsub {address_plain}' [{self.glyph('@')} {address_marked[1:-1]}] by {address_marked};",
            "} MARK_LOGIN;",
            "lookup HIDE_LOGIN {",
            f"sub {self.spell('://')} {address_marked}' lookup HIDE;",
            f"sub hidden {address_marked}' lookup HIDE;",
            "} HIDE_LOGIN;",
            "lookup UNMARK_LOGIN { sub %s by %s; } UNMARK_LOGIN;" % (marked, plain),
        ]
        hiding = ["MARK_CODE", "HIDE_SECRETS", "UNMARK_CODE", "MARK_LOGIN", "HIDE_LOGIN", "UNMARK_LOGIN"]
        # ccmp stays on in apps that have ligatures switched off
        lines.append("feature ccmp { %s } ccmp;" % " ".join(f"lookup {name};" for name in hiding))
        joins = list(self.terminal_joins())
        text = "[%s]" % " ".join(self.glyph(c) for c in ASCII)
        text_marked = "[%s]" % " ".join(self.marked(c) for c in ASCII)
        lines.append(f"lookup MARK {{ sub {text} by {text_marked}; }} MARK;")
        lines += [f"lookup JOIN_{i} {{ {rule} }} JOIN_{i};" for i, rule in enumerate(joins)]
        lines += [
            f"lookup JOIN_RIGHT {{ sub {text_marked} {text}' lookup MARK; }} JOIN_RIGHT;",
            f"lookup JOIN_LEFT {{ rsub {text}' {text_marked} by {text_marked}; }} JOIN_LEFT;",
            f"lookup UNJOIN {{ sub {text_marked} by {text}; }} UNJOIN;",
        ]
        joining = [f"JOIN_{i}" for i in range(len(joins))] + ["JOIN_RIGHT", "JOIN_LEFT", "UNJOIN"]
        lines.append("feature calt { %s } calt;" % " ".join(f"lookup {name};" for name in joining))
        return "\n".join(lines)


def add_glyphs(font, cmap):
    glyf, metrics = font["glyf"], font["hmtx"]
    width = metrics[cmap[ord("a")]][0]
    hhea = font["hhea"]
    pen = TTGlyphPen(None)
    left, right = -40, width + 40  # overlap so no gap shows between bars
    pen.moveTo((left, hhea.descent + 60))
    for point in ((left, hhea.ascent - 120), (right, hhea.ascent - 120), (right, hhea.descent + 60)):
        pen.lineTo(point)
    pen.closePath()
    bar = pen.glyph()
    for name in ("hidden", "hidden.quoted"):  # a quoted secret may contain spaces
        glyf[name] = deepcopy(bar)
        metrics[name] = (width, left)
    for name in dict.fromkeys(cmap[ord(c)] for c in ASCII + "\u00a0"):
        glyf[name + ".marked"] = deepcopy(glyf[name])
        metrics[name + ".marked"] = metrics[name]
    font.setGlyphOrder(list(glyf.glyphOrder))


def rename(font, style):
    postscript = FAMILY.replace(" ", "") + "-" + style
    names = {
        1: FAMILY, 2: style, 3: f"{VERSION};{postscript}", 4: f"{FAMILY} {style}",
        5: f"Version {VERSION}", 6: postscript,
    }
    table = font["name"]
    table.names = [r for r in table.names if r.nameID in (0, 13, 14)]
    for name_id, text in names.items():
        table.setName(text, name_id, 3, 1, 0x409)
        table.setName(text, name_id, 1, 0, 0)
    font["head"].fontRevision = float(VERSION)


def build(style):
    font = TTFont(f"base/JetBrainsMono-{style}.ttf", recalcTimestamp=False)
    cmap = font.getBestCmap()
    add_glyphs(font, cmap)
    del font["GSUB"]
    addOpenTypeFeaturesFromString(font, Rules(cmap).source())
    rename(font, style)
    folders = [Path("fonts")] + [Path("extension/fonts")] * (style == "Regular")
    for folder in folders:
        folder.mkdir(parents=True, exist_ok=True)
        font.save(folder / f"HushMono-{style}.ttf")


def share_with_extension():
    lists = {
        "KEY_FORMATS": KEY_FORMATS, "PLAIN_KEY_FORMATS": PLAIN_KEY_FORMATS,
        "SECRET_NAMES": SECRET_NAMES, "CAPITALS_ONLY_NAMES": CAPITALS_ONLY_NAMES,
        "VALUE": VALUE, "CODE_ENDS": CODE_ENDS,
    }
    lines = ["// Written by build.py. Change the lists there."]
    lines += [f"const {name} = {json.dumps(value)};" for name, value in lists.items()]
    Path("extension/lists.js").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    for style in ("Regular", "Bold"):
        build(style)
    share_with_extension()
