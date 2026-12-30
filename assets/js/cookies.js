/* Lumanta cookie notice.
   lumanta.co uses no advertising cookies. Google Analytics 4 (GA_ID below) is optional: it loads only after
   the visitor taps "Accept", and "Essential only" keeps it off and clears its cookies. The choice is kept
   in this browser only.
   Read the choice with window.lumantaConsent ("all", "essential" or null) or listen for "lumanta:consent". */
(function () {
  "use strict";
  var KEY = "lumanta-consent";
  var GA_ID = "G-6S8NC1W17B";   // Google Analytics 4 (lumanta.co web stream)
  var gaOn = false;
  function analytics(yes) {
    if (!GA_ID) return;
    window["ga-disable-" + GA_ID] = !yes;
    if (yes && !gaOn) {
      gaOn = true;
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag("consent", "default", { analytics_storage: "granted", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
      window.gtag("js", new Date());
      window.gtag("config", GA_ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
      var t = document.createElement("script"); t.async = true; t.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
      document.head.appendChild(t);
    }
    if (!yes) {
      if (gaOn) window.gtag("consent", "update", { analytics_storage: "denied" });
      var host = location.hostname.replace(/^www\./, "");
      document.cookie.split(";").forEach(function (c) {
        var n = c.trim().split("=")[0];
        if (/^_ga/.test(n)) ["", location.hostname, "." + host].forEach(function (d) { document.cookie = n + "=; Max-Age=0; path=/" + (d ? "; domain=" + d : ""); });
      });
    }
  }
  var read = function () { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  var save = function (v) { try { localStorage.setItem(KEY, v); } catch (e) {} };
  window.lumantaConsent = read();
  if (window.lumantaConsent) analytics(window.lumantaConsent === "all");

  function build(now) {
    var el = document.createElement("div");
    el.className = "cookie"; el.setAttribute("role", "region"); el.setAttribute("aria-label", "Cookie notice");
    el.innerHTML =
      '<img class="cookie__mark" src="assets/img/lumanta-mark.webp" width="480" height="531" alt="">' +
      '<p><b>Cookies?</b> We use what this site needs to work. With your OK, we also use Google Analytics to see which pages help people most. No ads, ever. ' +
      '<a href="privacy#cookies">Privacy Policy</a></p>' +
      '<div class="cookie__btns"><button type="button" class="cookie__no">Essential only</button><button type="button" class="cookie__ok">Accept</button></div>';
    document.body.appendChild(el);
    var close = function (v) {
      save(v); window.lumantaConsent = v; analytics(v === "all");
      try { window.dispatchEvent(new CustomEvent("lumanta:consent", { detail: v })); } catch (e) {}
      el.classList.remove("is-in"); setTimeout(function () { el.remove(); }, 800);
    };
    el.querySelector(".cookie__ok").addEventListener("click", function () { close("all"); });
    el.querySelector(".cookie__no").addEventListener("click", function () { close("essential"); });
    el.addEventListener("keydown", function (e) { if (e.key === "Escape") close("essential"); });
    // the homepage plays its intro first; everywhere else the notice slides up after a short pause
    var delay = now ? 30 : document.getElementById("loader") ? 5200 : 1400;
    setTimeout(function () { requestAnimationFrame(function () { el.classList.add("is-in"); }); }, delay);
  }

  function init() {
    if (!window.lumantaConsent) build();
    // "Cookie settings" links in the footer reopen the notice
    Array.prototype.forEach.call(document.querySelectorAll("[data-cookie-settings]"), function (b) {
      b.addEventListener("click", function (e) { e.preventDefault(); if (!document.querySelector(".cookie")) build(true); });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
