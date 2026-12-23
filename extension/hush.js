const BOXES = "textarea, input";
const CODE = "pre, code, kbd, samp, [contenteditable]";
const UNSEEN = "script, style, noscript, template, textarea, title";
// Shadow roots don't get hush.css, so they are given its rules here.
const STYLES = `
  :is(textarea, input):not(#_):not(#_) { font-family: "Hush Mono Web", monospace !important; }
  ::highlight(hush) { color: transparent; -webkit-text-fill-color: transparent; background-color: #888; text-shadow: none; }
  :where(*)::selection { background-color: #3b82f680; }
  *:not(#_):not(#_)::selection { color: currentColor !important; -webkit-text-fill-color: currentColor !important; }
`;
const INLINE = new Set(
  "A ABBR B BDI BDO CITE CODE DEL DFN EM FONT I INS KBD LABEL MARK Q S SAMP SMALL SPAN STRONG SUB SUP TIME U VAR WBR".split(" "),
);

// The browser paints these pieces of text as bars. The page itself is never changed.
const bars = new Highlight();
CSS.highlights.set("hush", bars);
const barsFrom = new Map();

const isInline = (node) => node.nodeType === Node.TEXT_NODE || INLINE.has(node.tagName);
const isElement = (node) => node.nodeType === Node.ELEMENT_NODE;

// The child of the surrounding block that holds this node.
const placeInBlock = (node) => {
  while (node.parentElement && INLINE.has(node.parentElement.tagName)) node = node.parentElement;
  return node;
};

const readText = (nodes, read = { text: "", pieces: [] }) => {
  for (const node of nodes) {
    if (node.nodeType === Node.TEXT_NODE) {
      read.pieces.push([read.text.length, node]);
      read.text += node.data;
    } else if (isInline(node)) readText(node.childNodes, read);
    else if (isElement(node)) read.text += "\n";
  }
  return read;
};

const clearBars = (node) => {
  barsFrom.get(node)?.forEach((bar) => bars.delete(bar));
  barsFrom.delete(node);
};

const isCodeNode = ({ parentElement: parent }) =>
  Boolean(parent) && (parent.closest(CODE) !== null || /mono|consol|courier/i.test(getComputedStyle(parent).fontFamily));

const hideIn = (nodes) => {
  const { text, pieces } = readText(nodes);
  for (const [, node] of pieces) clearBars(node);
  if (text.length < 5) return;
  const pieceAt = (index) => pieces.findLast(([from]) => from <= index);
  for (const [from, to] of findSecrets(text, (index) => isCodeNode(pieceAt(index)[1]))) {
    const [firstFrom, first] = pieceAt(from);
    const [lastFrom, last] = pieceAt(to - 1);
    const bar = new StaticRange({ startContainer: first, startOffset: from - firstFrom, endContainer: last, endOffset: to - lastFrom });
    bars.add(bar);
    barsFrom.set(first, [...(barsFrom.get(first) ?? []), bar]);
  }
};

const isSeen = (node) => !(isElement(node) ? node : node.parentElement)?.closest(UNSEEN);

// Reading only the lines around a change keeps long, growing logs fast.
const linesAround = (place) => {
  const nodes = [place];
  const reach = (node, next, add) => {
    while ((node = node[next])) {
      if (!isInline(node) && isElement(node)) return;
      add(node);
      if (node.textContent.includes("\n")) return;
    }
  };
  reach(place, "previousSibling", (node) => nodes.unshift(node));
  reach(place, "nextSibling", (node) => nodes.push(node));
  return nodes;
};

// Chrome redraws only the characters that changed, so a secret typed into a box would stay visible.
// Changing a font setting makes it apply the font's rules to the whole text again.
let redraws = 0;
const redrawBox = (event) => {
  const box = event.composedPath()[0];
  if (box.matches?.(BOXES)) box.style.setProperty("font-feature-settings", `"hush" ${++redraws}`, "important");
};

const shadowOf = (element) =>
  element instanceof HTMLElement &&
  (globalThis.chrome?.dom?.openOrClosedShadowRoot?.(element) ?? element.openOrClosedShadowRoot ?? element.shadowRoot);

const watched = new WeakSet();
const watch = (root) => {
  if (watched.has(root)) return;
  watched.add(root);
  if (root !== document) {
    const sheet = new CSSStyleSheet();
    sheet.replaceSync(STYLES);
    root.adoptedStyleSheets = [...root.adoptedStyleSheets, sheet];
    root.addEventListener("input", redrawBox, true);
  }
  root.addEventListener("hush-shadow", (event) => watch(shadowOf(event.target)), true);
  new MutationObserver(update).observe(root, { subtree: true, childList: true, characterData: true });
  hideAll(root);
};

const hideAll = (top) => {
  for (const block of [top, ...top.querySelectorAll("*")]) {
    if (!isInline(block) && isSeen(block)) hideIn(block.childNodes);
    const shadow = shadowOf(block);
    if (shadow) watch(shadow);
  }
};

const update = (changes) => {
  const places = new Set();
  const added = new Set();
  for (const { target, type, addedNodes, previousSibling, nextSibling } of changes) {
    if (!target.isConnected) continue;
    const touched = type === "characterData" ? [target] : [...addedNodes, previousSibling, nextSibling];
    for (const node of touched) {
      if (!node?.isConnected) continue;
      if (isInline(node)) places.add(placeInBlock(node));
    }
    for (const node of addedNodes) if (isElement(node) && node.isConnected) added.add(node);
  }
  for (const node of barsFrom.keys()) if (!node.isConnected) clearBars(node);
  for (const element of added) if (!added.has(element.parentElement)) hideAll(element);
  const done = new Set();
  for (const place of places) {
    if (done.has(place) || !isSeen(place)) continue;
    const lines = linesAround(place);
    lines.forEach((node) => done.add(node));
    hideIn(lines);
  }
};

// Firefox can't find the font through hush.css.
const loadFontInFirefox = async () => {
  const address = chrome.runtime.getURL("fonts/HushMono-Regular.ttf");
  if (!address.startsWith("moz-extension:")) return;
  const file = await fetch(address);
  document.fonts.add(new FontFace("Hush Mono Web", await file.arrayBuffer()));
};

loadFontInFirefox();
document.addEventListener("input", redrawBox, true);
watch(document);
