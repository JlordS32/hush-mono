# Hush Mono: a coding font that hides API keys and passwords

Hush Mono is a free, open source coding font that hides your API keys and passwords on screen. They show as solid bars, while the file and anything you copy stay the same. Made for live streaming, recording and sharing your screen in VS Code, supported terminals and the browser.

![Hush Mono in VS Code, with API keys and passwords shown as solid bars](screenshot.png)

**It guards against accidents. It is not security.** Anyone with the file still has the key, and a key format the font doesn't know will show. Check your own setup with `fake-keys.txt` before you share your screen.

## Quick start

1. Download `hush-mono-1.3.zip` from the [latest release](https://github.com/JlordS32/hush-mono/releases/latest) and unzip it.
2. Install both files in the `fonts` folder. On Windows, select both, right-click and choose Install for all users. On a Mac, double-click each one.
3. In VS Code, press Ctrl+Shift+P (Cmd+Shift+P on a Mac), run **Preferences: Open User Settings (JSON)** and add these lines inside the outer brackets:

   ```json
   "editor.fontFamily": "Hush Mono",
   "terminal.integrated.fontFamily": "Hush Mono",
   "terminal.integrated.fontLigatures.enabled": true,
   "terminal.integrated.gpuAcceleration": "off"
   ```

4. Restart VS Code and open `fake-keys.txt`. The top half should be bars.

If you use PowerShell in VS Code, there is [one more step](docs/install.md#powershell-in-vs-code). The [install guide](docs/install.md) also covers Windows Terminal, the Mac's Terminal, other apps and the browser extension for websites.

## What it hides

- Keys from OpenAI, Anthropic, GitHub, GitLab, AWS, Google, Stripe, Slack and others. The full list is at the top of [`build.py`](build.py).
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

## More

- [Install guide](docs/install.md), with fixes for common problems and how to uninstall
- [How it works](docs/how-it-works.md)
- [Contributing](CONTRIBUTING.md): add a key format, build and test
- [Changelog](CHANGELOG.md)

## Credits

Based on [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), without its ligatures. Most key formats come from [gitleaks](https://github.com/gitleaks/gitleaks). Released under the [SIL Open Font License](OFL.txt). Not affiliated with JetBrains.
