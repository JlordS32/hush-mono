// Runs inside the page, to notice shadow roots added to elements that are already there.
const attachShadow = Element.prototype.attachShadow;
Element.prototype.attachShadow = function (options) {
  const root = attachShadow.call(this, options);
  this.dispatchEvent(new Event("hush-shadow"));
  return root;
};
