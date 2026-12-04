/* app.js – bootstrap: access gate, then load state, wire header, check folder access, render. */
"use strict";
(function (OE) {
  var GATE_KEY = "dk.gate.unlocked", booted = false;
  OE.S = OE.loadState();
  function gateLang() { return OE.S.lang === "fr" ? "fr" : "nl"; }
  function unlocked() {
    try { return localStorage.getItem(GATE_KEY) === OE.CFG.accessHash; } catch (e) { return false; }
  }
  function armLock() {
    var b = OE.$("lock"); if (!b) return;
    var tip = OE.T[gateLang()].gateLock;
    b.title = tip; b.setAttribute("aria-label", tip); b.hidden = false;
  }
  function showGate() {
    document.body.classList.add("locked");
    var g = OE.$("gate"); if (g) g.hidden = false;
    var t = OE.T[gateLang()];
    OE.$("gateTitle").textContent = t.gateTitle;
    OE.$("gateP").textContent = t.gateText;
    OE.$("gateOpen").textContent = t.gateOpen;
    var err = OE.$("gateErr"); if (err) { err.hidden = true; err.textContent = ""; }
    [].forEach.call(document.querySelectorAll("#gateSeg button"), function (b) { b.classList.toggle("on", !!OE.S.lang && b.dataset.l === OE.S.lang); });
    var lock = OE.$("lock"); if (lock) lock.hidden = true;
  }
  function boot() {
    document.body.classList.remove("locked");
    var g = OE.$("gate"); if (g) g.hidden = true;
    armLock();
    if (booted) { OE.render(1); return; }
    booted = true;
    OE.fs.init().then(function () { OE.render(1); if (OE.refreshDesktopIcon) OE.refreshDesktopIcon(); });
  }
  function hex(buf) {
    var bytes = new Uint8Array(buf), s = "", i;
    for (i = 0; i < bytes.length; i++) s += ("0" + bytes[i].toString(16)).slice(-2);
    return s;
  }
  function submitGate() {
    var input = OE.$("gateCode"), raw = "dk-apps-gate:" + String(input.value || "").trim();
    crypto.subtle.digest("SHA-256", new TextEncoder().encode(raw)).then(function (buf) {
      var dig = hex(buf);
      if (dig === OE.CFG.accessHash) {
        try { localStorage.setItem(GATE_KEY, dig); } catch (e) {}
        input.value = "";
        boot();
      } else {
        var err = OE.$("gateErr");
        err.hidden = false; err.textContent = OE.T[gateLang()].gateBad;
        try { input.focus(); } catch (e2) {}
      }
    }).catch(function () {
      var err = OE.$("gateErr");
      err.hidden = false; err.textContent = OE.T[gateLang()].gateBad;
    });
  }
  function setLang(code) {
    OE.S.lang = code; OE.save();
    if (!unlocked()) showGate();
    else { armLock(); OE.render(1); }
  }
  [].forEach.call(document.querySelectorAll("#seg button, #gateSeg button"), function (b) {
    b.onclick = function () { setLang(b.dataset.l); };
  });
  [].forEach.call(document.querySelectorAll("#line button"), function (b) {
    b.onclick = function () {
      if ((OE.S.line === "ESA" ? "ESA" : "ESC") === b.dataset.line) return;
      OE.S.line = b.dataset.line === "ESA" ? "ESA" : "ESC"; OE.save();
      var cat = OE.catalog(), f = OE.mem && OE.mem.form;
      if (f && f.fam && f.fam !== OE.CFG.OTHER && !cat[f.fam]) { f.fam = ""; f.sub = ""; f.famOther = ""; f.subOther = ""; OE.mem.sel = null; }
      (OE.fs.bindLine ? OE.fs.bindLine() : Promise.resolve()).then(function () {
        if (OE.fs.state === "granted" && OE.S.screen === "folder") OE.S.screen = "form";
        OE.render(1);
      });
    };
  });
  OE.$("help").onclick = OE.showHelp;
  OE.$("set").onclick = function () { if (unlocked()) OE.go("settings"); };
  OE.$("lock").onclick = function () {
    try { localStorage.removeItem(GATE_KEY); } catch (e) {}
    var c = OE.$("gateCode"); if (c) c.value = "";
    showGate();
  };
  OE.$("gateOpen").onclick = submitGate;
  OE.$("gateCode").onkeydown = function (e) { if (e.key === "Enter") submitGate(); };
  /* Logo files missing (img/logo-full.svg, img/logo-mark.svg) -> clearly marked placeholder slot. */
  var lg = OE.$("brand-logo");
  function noLogo() { OE.$("brand").classList.add("logo-missing"); }
  lg.addEventListener("error", noLogo); if (lg.complete && !lg.naturalWidth) noLogo();
  window.addEventListener("load", OE.fitBrand);
  if (unlocked()) boot(); else showGate();
  /* PWA: service worker (relative path -> scope /Paramtool/ on GitHub Pages). Precaches the whole app for offline use;
     offline.js shows the update banner / offline badge. */
  OE.swReady = ("serviceWorker" in navigator && window.isSecureContext)
    ? new Promise(function (ok) { window.addEventListener("load", function () { navigator.serviceWorker.register("sw.js?v2026.12.04-3", { scope: "./" }).then(ok, function () { ok(null); }); }); }).then(OE.swSetup)
    : Promise.resolve(null);
})(window.OE);
