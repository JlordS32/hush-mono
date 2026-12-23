# Hush Mono

A coding font that hides your API keys and passwords. They show as solid bars on screen, while the file and anything you copy stay the same. Made for streaming, recording and sharing your screen.

![Hush Mono in VS Code](screenshot.png)

**It guards against accidents. It is not security.** Anyone with the file still has the key, and a key format the font doesn't know will show.

## Install

1. Install both files in `fonts/`.
2. Add these lines to your VS Code settings (`Preferences: Open User Settings (JSON)`):

```json
"editor.fontFamily": "Hush Mono",
"terminal.integrated.fontFamily": "Hush Mono",
"terminal.integrated.fontLigatures.enabled": true,
"terminal.integrated.gpuAcceleration": "off"
```

3. Open `fake-keys.txt` in the editor, then print it in the terminal. The top half should be hidden in both.

The editor only needs the first line. The terminal needs the other three: without them it draws text piece by piece, and secrets show.

For Windows Terminal, put this in your profile. It isn't tested yet:

```json
"font": { "face": "Hush Mono", "features": { "calt": 1 } }
```

### Websites

The browser extension uses Hush Mono for code and text boxes on every page. It collects nothing and sends nothing.

1. In Chrome, open `chrome://extensions` and turn on Developer mode.
2. Choose Load unpacked and pick the `extension` folder.
3. Reload any pages that are already open.

## What it hides

- Keys from OpenAI, Anthropic, GitHub, GitLab, AWS, Google, Stripe, Slack and others. The full list is at the top of `build.py`.
- Values after a name ending in `password`, `secret`, `token`, `api_key` and similar, such as `DB_PASSWORD=hunter2` or `"token": "abc123"`.
- The login in addresses such as `postgres://user:password@host`.

## What it misses

- Unknown key formats under ordinary names, and private key files.
- Unquoted values after the first space.
- Unquoted values after a colon or a lowercase name that contain `,` `;` or a bracket. They look like code.
- A key you are still typing, until it is long enough to recognise.
- The rest of a key that wraps onto a second line.
- In the VS Code terminal: a value in a different colour from its name, which is common in PowerShell while you type. Keys with a known prefix are still hidden.
- In the VS Code terminal: a secret on the line you are editing, while the cursor is inside that text.

- On websites: keys in ordinary text outside code and text boxes, sites that draw their own text such as Google Docs, and parts of a page built as web components (shadow DOM).
- A value whose name is bold when the value isn't, or the other way round.

The bars show how long a secret is, and editors that colour brackets can show where a bracket is. Now and then ordinary code gets hidden too, such as `str` in `token: str`.

## Where it works

| App | Result |
| --- | --- |
| VS Code editor | Works |
| VS Code terminal | Works with the settings above |
| Websites in Chrome | Works with the extension, in code and text boxes |
| kitty | Partly. Misses values after a space, such as `password: hunter2` |
| Everything else | Not tested. Check with `fake-keys.txt` |

VS Code was tested as code-server 4.151 (VS Code 1.151) on Linux, and kitty as 0.32.

## Change what it hides

Edit the lists at the top of `build.py`, then run:

```
pip install fonttools uharfbuzz
python build.py
python test.py
```

## Credits

Based on [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), without its ligatures. Most key formats come from [gitleaks](https://github.com/gitleaks/gitleaks). Released under the SIL Open Font License in `OFL.txt`. Not affiliated with JetBrains.
