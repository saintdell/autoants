/* autoants.com visit counter (Lane 2026-11-29). Counts page views and call-button clicks: no cookies, no IP or
   personal detail stored, nothing sent to a third party. Skipped when the browser sends Do-Not-Track or Global
   Privacy Control. The counts live in our own worker (workers/autoants-leads/stats.js in tle-main). */
(function () {
  try {
    if (navigator.doNotTrack === "1" || window.doNotTrack === "1" || navigator.globalPrivacyControl) return;
    var W = "https://autoants-leads.saintdell.workers.dev/hit";
    var q = new URLSearchParams(location.search);
    var r = (q.get("ref") || q.get("utm_source") || "").toLowerCase();
    var d = (document.referrer || "").toLowerCase();
    var s = "direct";
    if (r === "card" || r === "postcard" || r === "email") s = r;
    else if (d) {
      if (d.indexOf(location.host) >= 0) s = "internal";
      else if (/google\./.test(d)) s = "google";
      else if (/bing\.|duckduckgo|yahoo\./.test(d)) s = "bing";
      else if (/chatgpt|openai|perplexity|gemini|claude\.ai|copilot/.test(d)) s = "ai";
      else if (/facebook|fb\./.test(d)) s = "facebook";
      else if (/instagram/.test(d)) s = "instagram";
      else if (/linkedin/.test(d)) s = "linkedin";
      else if (/nextdoor/.test(d)) s = "nextdoor";
      else if (/mail\./.test(d)) s = "email";
      else s = "other";
    }
    var send = function (e) {
      var b = JSON.stringify({ e: e, p: location.pathname, s: s });
      if (navigator.sendBeacon) navigator.sendBeacon(W, new Blob([b], { type: "text/plain" }));
      else fetch(W, { method: "POST", body: b, keepalive: true, mode: "no-cors" });
    };
    send("view");
    document.addEventListener("click", function (ev) {
      var a = ev.target && ev.target.closest && ev.target.closest("[data-cta], a.btn, a[href*='#contact'], a[href*='/book']");
      if (a) send("cta");
    }, true);
  } catch (e) { /* never break the page */ }
})();
