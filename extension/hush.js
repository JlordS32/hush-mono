// Chrome redraws only the characters that changed, so a secret being typed would stay visible.
// Changing a font setting on the element makes it apply the font's rules to the whole text again.
const COVERED = "pre, code, kbd, samp, textarea, input, [contenteditable]";

let redraws = 0;

const redraw = (node) => {
  const element = (node.nodeType === Node.ELEMENT_NODE ? node : node.parentElement)?.closest(COVERED);
  if (!element) return;
  element.style.setProperty("font-feature-settings", `"hush" ${++redraws}`, "important");
};

document.addEventListener("input", (event) => redraw(event.composedPath()[0]), true);

new MutationObserver((changes) => {
  new Set(changes.map((change) => change.target)).forEach(redraw);
}).observe(document, { subtree: true, childList: true, characterData: true });
