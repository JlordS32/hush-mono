// The same rules as the font, written as regular expressions.
const escape = (text) => text.replace(/[\\^$.*+?()[\]{}|/-]/g, "\\$&");
const oneOf = (chars) => `[${escape(chars)}]`;
const either = (words) => `(?:${words.join("|")})`;
const anyCase = (name) =>
  [...name].map((c) => (c === "_" ? "[_-]" : `[${c}${c.toUpperCase()}]`)).join("");

const value = oneOf(VALUE);
const hideable = oneOf(VALUE + CODE_ENDS + "<>\\");
const start = oneOf(VALUE.replace(/[=:]/g, ""));
const login = oneOf(VALUE.replace(/[/@]/g, ""));
const space = "[ \\u00a0]";
const quote = "[\"'`]";
const names = either(SECRET_NAMES.map(anyCase));
const capitals = either([...SECRET_NAMES.map((name) => name.toUpperCase()), ...CAPITALS_ONLY_NAMES]);
const runsIntoCode = `${value}*${oneOf(CODE_ENDS)}`;

const rule = (before, secret) => new RegExp(`(?<=${before})${secret}`, "g");

const KNOWN_KEYS = [
  ...KEY_FORMATS.map(([prefix, length]) => rule(`(?<![\\w-])${escape(prefix)}`, `${value}{${length}}${hideable}*`)),
  ...PLAIN_KEY_FORMATS.map(([prefix, length]) =>
    rule(`(?<![\\w-])${escape(prefix)}`, `[A-Za-z0-9]{${length}}${hideable}*`),
  ),
  rule(`${anyCase("bearer")}${space}`, `${value}{20}${hideable}*`),
  rule("://", `${login}+(?=@)`),
  rule(`${capitals}=`, `${oneOf(VALUE.replace(/[=:]/g, "") + CODE_ENDS + "<>\\")}${hideable}*`),
];
const NAMED = [
  rule(`(?:${names}|${either(CAPITALS_ONLY_NAMES)})(?:${quote}?[=:]${space}?|${space}[=:]${space})${quote}`, `[^"'\`\\n]+`),
  rule(`${names}(?:=|:${space})`, `(?!${runsIntoCode})${start}${hideable}*`),
];
const NAMED_IN_PROSE = rule(`${names}(?:=|:${space})`, `(?=${value}*\\d)${start}${value}*(?<![.!?:])`);

// Prose says things like "Password: must be long", so there a value needs a digit to count.
const findSecrets = (text, isCode) => {
  const matches = KNOWN_KEYS.flatMap((pattern) => [...text.matchAll(pattern)]);
  for (const pattern of NAMED) matches.push(...[...text.matchAll(pattern)].filter((match) => /\d/.test(match[0]) || isCode(match.index)));
  matches.push(...[...text.matchAll(NAMED_IN_PROSE)].filter((match) => !isCode(match.index)));
  return matches.map((match) => [match.index, match.index + match[0].length]);
};
