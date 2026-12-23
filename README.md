# Hush Mono

A coding font that hides your API keys and passwords. They show as solid bars on screen, while the file and anything you copy stay the same. Made for streaming, recording and sharing your screen.

![Hush Mono in VS Code](screenshot.png)

**It guards against accidents. It is not security.** Anyone with the file still has the key, and a key format the font doesn't know will show.

## Install

1. Install both files in `fonts/`.
2. In VS Code, open Settings, search for "font family" and enter `Hush Mono`.
3. Open `fake-keys.txt` and check that the top half is hidden.

You don't need to turn on ligatures.

## What it hides

- Keys from OpenAI, Anthropic, GitHub, GitLab, AWS, Google, Stripe, Slack and others. The full list is at the top of `build.py`.
- Values after a name ending in `password`, `secret`, `token`, `api_key` and similar, such as `DB_PASSWORD=hunter2` or `"token": "abc123"`.
- The login in addresses such as `postgres://user:password@host`.

## What it misses

- Unknown key formats under ordinary names, and private key files.
- Unquoted values after the first space.
- Unquoted values after a colon or a lowercase name that contain `,` `;` or a bracket. They look like code.
- A key you are still typing, until it is long enough to recognise.

The bars show how long a secret is, and editors that colour brackets can show where a bracket is. Now and then ordinary code gets hidden too, such as `str` in `token: str`.

## Where it works

| App | Result |
| --- | --- |
| VS Code editor | Works. Tested in the browser version on Linux |
| VS Code built-in terminal | Hides nothing in the browser version |
| kitty terminal | Partly. Misses values after a space, such as `password: hunter2` |
| Everything else | Not tested. Check with `fake-keys.txt` |

## Change what it hides

Edit the lists at the top of `build.py`, then run:

```
pip install fonttools
python build.py
```

## Credits

Based on [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), without its ligatures. Most key formats come from [gitleaks](https://github.com/gitleaks/gitleaks). Released under the SIL Open Font License in `OFL.txt`. Not affiliated with JetBrains.
