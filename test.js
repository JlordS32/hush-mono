// Checks that the extension hides the same things as the font.
const { readFileSync } = require("fs");
const { runInNewContext } = require("vm");

const code = ["lists.js", "find.js"].map((name) => readFileSync(`extension/${name}`, "utf8"));
const findSecrets = runInNewContext(`${code.join("\n")};findSecrets`);
const { hidden, visible } = JSON.parse(readFileSync("cases.json", "utf8"));

const draw = (text, isCode) => {
  const letters = text.split("");
  for (const [from, to] of findSecrets(text, () => isCode)) letters.fill("\u2588", from, to);
  return letters.join("");
};

const checks = [
  ...hidden.map(([before, secret, after]) => [before + secret + after, before + "\u2588".repeat(secret.length) + after, true]),
  ...visible.flatMap((text) => [[text, text, true], [text, text, false]]),
  ["Password: must be long", "Password: must be long", false],
  ["My password: hunter2, thanks.", "My password: \u2588\u2588\u2588\u2588\u2588\u2588\u2588, thanks.", false],
];
const failed = checks.filter(([text, expected, isCode]) => draw(text, isCode) !== expected);
failed.forEach(([text, expected, isCode]) => console.log(`expected: ${expected}\n  drawn:  ${draw(text, isCode)}`));
console.log(failed.length ? "failed" : "passed");
process.exit(failed.length ? 1 : 0);
