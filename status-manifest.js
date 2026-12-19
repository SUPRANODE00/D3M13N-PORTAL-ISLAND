/* Shared status-manifest gate (browser + Node, zero dependency).
   Placeholder price/payment/licence -> UNAVAILABLE, value null.
   Mirror of status_manifest.py; parity-tested against it.
   Erik Ivan Rivera, DBA D3M13N CAPSULECRAFT. external_actions_enabled=false. */
(function (root) {
  "use strict";
  var PLACEHOLDER = /placeholder|unchosen|pending|tbd|todo|insert|supplies|choose|not\s+(yet\s+)?(set|chosen|supplied|available)|unavailable|none|null/i;
  function gateValue(value) {
    if (value === null || value === undefined)
      return { status: "UNAVAILABLE", value: null, display: "UNAVAILABLE" };
    if (typeof value === "object") {
      if (value.status === "UNAVAILABLE" || value.value == null)
        return { status: "UNAVAILABLE", value: null, display: "UNAVAILABLE" };
      value = value.value;
    }
    var text = String(value).trim();
    if (!text || PLACEHOLDER.test(text))
      return { status: "UNAVAILABLE", value: null, display: "UNAVAILABLE" };
    return { status: "AVAILABLE", value: text, display: text };
  }
  function gateOffer(offer) {
    offer = offer || {};
    return {
      price: gateValue(offer.price),
      payment: gateValue(offer.payment !== undefined ? offer.payment : offer.payment_link),
      licence: gateValue(offer.licence !== undefined ? offer.licence : offer.license)
    };
  }
  function offerChipText(manifest) {
    var o = gateOffer(Object.keys((manifest && manifest.offer) || {}).reduce(function (acc, k) {
      var v = manifest.offer[k];
      acc[k] = v && typeof v === "object" ? v.value : v;
      return acc;
    }, {}));
    return "Price " + o.price.display + " · Payment " + o.payment.display +
           " · Licence " + o.licence.display;
  }
  var api = { gateValue: gateValue, gateOffer: gateOffer, offerChipText: offerChipText,
              SCHEMA: "d3m13n.status-manifest/v1" };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.D3M13NStatusManifest = api;
})(typeof window !== "undefined" ? window : globalThis);
