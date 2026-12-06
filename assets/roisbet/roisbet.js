/* Page "Reconstruire RoisBet" : langue FR / EN, theme, menu. Le contenu reste lisible sans ce script. */
(function () {
  var root = document.documentElement;
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* stockage indisponible */ } }
  };
  var TITLES = {
    fr: "Reconstruire RoisBet · Série en 21 épisodes · Noumabeu Moutacdie Jordan",
    en: "Rebuilding RoisBet · A 21-episode series · Noumabeu Moutacdie Jordan"
  };
  var LABELS = {
    fr: { toggle: "Passer le site en anglais", btn: "EN" },
    en: { toggle: "Switch site to French", btn: "FR" }
  };
  var lang = store.get("lang");
  if (lang !== "en" && lang !== "fr") lang = navigator.language && navigator.language.toLowerCase().indexOf("fr") === 0 ? "fr" : "en";

  var ATTRS = ["alt", "aria-label", "title"];
  function apply() {
    root.lang = lang;
    document.title = TITLES[lang];
    document.querySelectorAll("[data-en]").forEach(function (n) {
      if (n.dataset.fr === undefined) n.dataset.fr = n.textContent;
      n.textContent = lang === "en" ? n.dataset.en : n.dataset.fr;
    });
    ATTRS.forEach(function (a) {
      document.querySelectorAll("[data-en-" + a + "]").forEach(function (n) {
        var k = "fr" + a.replace("-", "");
        if (n.dataset[k] === undefined) n.dataset[k] = n.getAttribute(a) || "";
        n.setAttribute(a, lang === "en" ? n.getAttribute("data-en-" + a) : n.dataset[k]);
      });
    });
    var btn = document.getElementById("lang-toggle");
    btn.textContent = LABELS[lang].btn;
    btn.setAttribute("aria-label", LABELS[lang].toggle);
    btn.title = LABELS[lang].toggle;
  }
  document.getElementById("lang-toggle").addEventListener("click", function () {
    lang = lang === "fr" ? "en" : "fr";
    store.set("lang", lang);
    apply();
  });

  document.getElementById("theme-toggle").addEventListener("click", function () {
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    root.style.colorScheme = next;
    store.set("theme", next);
  });

  var burger = document.getElementById("burger");
  var links = document.getElementById("navlinks");
  burger.addEventListener("click", function () {
    var open = links.classList.toggle("open");
    burger.setAttribute("aria-expanded", String(open));
  });
  links.addEventListener("click", function (e) {
    if (e.target.closest("a")) { links.classList.remove("open"); burger.setAttribute("aria-expanded", "false"); }
  });

  document.getElementById("year").textContent = new Date().getFullYear();
  apply();
})();
