# How it works

## The font

Fonts can swap one character shape for another depending on the text around it. Coding fonts use this to join `=>` into an arrow. Hush Mono uses it to swap the characters of a secret for bars. Only the drawing changes, so the file, search and copied text stay the same.

`build.py` writes these swap rules from the lists at the top of the file and adds them to JetBrains Mono.

- The hiding rules are in the `ccmp` feature, because apps keep it on even when ligatures are turned off.
- A value that runs into `,` `;` or a bracket is treated as code, so `token: getToken(),` stays readable. The rules mark such text first, then skip it.
- The `calt` feature hides nothing. The VS Code terminal draws text piece by piece and only joins text that `calt` rules mention, so these rules tell it which lines to draw whole. Each rule has its own small lookup, because one large lookup makes VS Code run out of memory.

A font rule only sees the text an app hands over in one piece. Some apps split text at spaces or where the colour changes, and the font can't work around that. This explains most of the gaps in the [README table](../README.md#where-it-works).

## The extension

Websites split text into many small pieces, so the extension finds secrets itself instead of relying on the font.

| File | Job |
| --- | --- |
| `lists.js` | The lists from `build.py`. Written by the build, so don't edit it |
| `find.js` | The font's rules as regular expressions |
| `hush.js` | Watches the page and asks the browser to paint bars over what `find.js` finds |
| `shadow.js` | Notices web components that are added later |
| `hush.css` | How the bars look, and the font for text boxes |

The page's text is never changed. The bars use the browser's Custom Highlight API. Text boxes can't be painted that way, so they use the font.
