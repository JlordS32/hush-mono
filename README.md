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

If you use PowerShell in the VS Code terminal, also add this line to your PowerShell profile (`notepad $PROFILE`). PowerShell colours a value differently from its name, and VS Code then can't tell they belong together:

```powershell
Set-PSReadLineOption -Colors @{ Variable = 'White'; Operator = 'White'; String = 'White' }
```

In other apps, pick Hush Mono as the font. Windows Terminal and the Mac's Terminal need nothing else.

### Websites

The browser extension hides the same things on every page. It collects nothing and sends nothing.

- **Chrome and Edge:** open `chrome://extensions`, turn on Developer mode, choose Load unpacked and pick the `extension` folder.
- **Firefox:** open `about:debugging#/runtime/this-firefox`, choose Load Temporary Add-on and pick `extension/manifest.json`. Firefox removes it when you close the browser.

Then reload any pages that are already open.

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
- In some apps, a value in a different colour from its name. The table below says which. Keys with a known prefix are still hidden.
- In the VS Code terminal: a secret on the line you are editing, while the cursor is inside that text.
- On websites: text drawn as a picture, such as in Google Docs, and passwords without a digit in ordinary sentences, such as `password: horse`.
- In Firefox: a secret you have selected with the mouse.

The bars show how long a secret is, and editors that colour brackets can show where a bracket is. Now and then ordinary code gets hidden too, such as `str` in `token: str`.

## Where it works

| App | Result |
| --- | --- |
| VS Code editor | Works |
| VS Code terminal | Works with the settings above, unless name and value have different colours |
| Windows Terminal | Works |
| Terminal on Mac | Works |
| Websites in Chrome and Firefox | Works with the extension |
| Ghostty | Works, unless name and value have different colours |
| IntelliJ, Kate | Partly. Works in plain text, but values show in files with coloured names, such as `.yaml` and `.properties` |
| kitty, WezTerm | Partly. Misses values after a space, such as `password: hunter2` |
| Konsole | Partly, like kitty, and only with Word Mode and its ASCII option turned on in the profile |
| Zed on Linux | Partly. Misses values after a space, logins in addresses, and keys with hyphens in them |
| iTerm2, GNOME Terminal, Alacritty, Emacs | Doesn't work |
| Everything else | Not tested. Check with `fake-keys.txt` |

Other JetBrains editors should behave like IntelliJ.

Tested in December 2026: Windows Terminal 1.25 and VS Code on Windows, Terminal, Ghostty and iTerm2 on a Mac, the rest on Linux. Edge wasn't tested, but runs the same extensions as Chrome.

## Change what it hides

Edit the lists at the top of `build.py`, then run:

```
pip install fonttools uharfbuzz
python build.py
python test.py
node test.js
```

## Credits

Based on [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), without its ligatures. Most key formats come from [gitleaks](https://github.com/gitleaks/gitleaks). Released under the SIL Open Font License in `OFL.txt`. Not affiliated with JetBrains.
