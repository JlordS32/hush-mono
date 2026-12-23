# Install guide

Download the zip files from the [latest release](https://github.com/JlordS32/hush-mono/releases/latest):

- `hush-mono-1.3.zip` has the two font files, `fake-keys.txt` and the licence.
- `hush-mono-extension-1.3.zip` has the browser extension.

## 1. Install the font

| System | Steps |
| --- | --- |
| Windows | Select both files in `fonts`, right-click, choose Install for all users |
| Mac | Double-click each file in `fonts` and choose Install |
| Linux | Copy both files to `~/.local/share/fonts`, then run `fc-cache -f` |

Restart any app that was open. In apps with a font picker, the font is called **Hush Mono**.

## 2. Set up your app

### VS Code

Press Ctrl+Shift+P (Cmd+Shift+P on a Mac), run **Preferences: Open User Settings (JSON)** and add these lines inside the outer brackets. If other settings come after them, put a comma after the last line.

```json
"editor.fontFamily": "Hush Mono",
"terminal.integrated.fontFamily": "Hush Mono",
"terminal.integrated.fontLigatures.enabled": true,
"terminal.integrated.gpuAcceleration": "off"
```

The editor only needs the first line. The terminal needs the other three. Without them it draws text piece by piece, and secrets show.

### PowerShell in VS Code

While you type, PowerShell gives a value a different colour from its name. The VS Code terminal then can't tell they belong together, and the value shows. Giving both the same colour fixes it.

1. Run this in PowerShell to open your profile. It creates the file if you don't have one:

   ```powershell
   if (!(Test-Path $PROFILE)) { New-Item $PROFILE -Force }; notepad $PROFILE
   ```

2. Add this line, save, and open a new terminal:

   ```powershell
   Set-PSReadLineOption -Colors @{ Variable = 'White'; Operator = 'White'; String = 'White' }
   ```

If PowerShell says running scripts is disabled, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once. This lets PowerShell run scripts you wrote yourself.

Windows Terminal doesn't need this step.

### Windows Terminal

Open Settings, choose Defaults under Profiles, then Appearance, and set Font face to Hush Mono.

### Terminal on Mac

Open Settings, choose Profiles, and change the font to Hush Mono.

### Ghostty

Add this line to your config file:

```
font-family = Hush Mono
```

### Other apps

Set the font to Hush Mono in the app's settings. The [table in the README](../README.md#where-it-works) lists what each tested app misses.

## 3. Install the browser extension

It hides the same things on every website. It collects nothing and sends nothing. It isn't in the browser stores yet, so you load it by hand.

Unzip `hush-mono-extension-1.3.zip` into a folder you will keep.

**Chrome and Edge**

1. Open `chrome://extensions`, or `edge://extensions` in Edge.
2. Turn on Developer mode.
3. Choose Load unpacked and pick the unzipped `hush-mono-extension` folder.
4. Reload any pages that are already open.

**Firefox 140 or later**

1. Open `about:debugging#/runtime/this-firefox`.
2. Choose Load Temporary Add-on and pick `manifest.json` in the unzipped folder.
3. Reload any pages that are already open.

Firefox removes the extension when you close the browser, so you need to load it again each time.

## 4. Check it

Open `fake-keys.txt` in your editor, then print it in your terminal with `cat fake-keys.txt`. The top half should be bars and the bottom half should be readable. Do this in every app you plan to show.

## If something shows

- **Nothing is hidden anywhere:** the app isn't using the font. Check the name is exactly `Hush Mono`, and restart the app.
- **Hidden in the VS Code editor but not its terminal:** one of the three `terminal.integrated` settings is missing.
- **Hidden when printed but not while typing in PowerShell:** follow [the PowerShell step](#powershell-in-vs-code).
- **One key is never hidden:** the font doesn't know its format. [Add it](../CONTRIBUTING.md#add-a-key-format) or [open an issue](https://github.com/JlordS32/hush-mono/issues) with a made-up example. Never post a real key.
- **Another app shows everything:** some apps ignore the font features Hush Mono relies on. The README table lists the known ones.

## Update or uninstall

To update, install the new font files over the old ones and restart your apps. For the extension, replace the files in its folder and press the reload button on the extensions page.

To uninstall, change the font back in each app first, then remove both Hush Mono files from your system's fonts. Remove the extension from the browser's extensions page.
