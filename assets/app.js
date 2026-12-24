(function () {
  // Sprachumschaltung auf Funktionsseiten: Beide / DE / TR
  var KEY = "ff-lang";
  function setLang(lang) {
    document.body.classList.remove("lang-both", "lang-de", "lang-tr");
    document.body.classList.add("lang-" + lang);
    var btns = document.querySelectorAll("[data-lang]");
    for (var i = 0; i < btns.length; i++) {
      btns[i].setAttribute("aria-pressed", btns[i].getAttribute("data-lang") === lang ? "true" : "false");
    }
    try { localStorage.setItem(KEY, lang); } catch (e) {}
  }
  var saved = "both";
  try { saved = localStorage.getItem(KEY) || "both"; } catch (e) {}
  if (document.querySelector("[data-lang]")) {
    setLang(saved);
    document.addEventListener("click", function (ev) {
      var b = ev.target.closest("[data-lang]");
      if (b) setLang(b.getAttribute("data-lang"));
    });
  }

  // Geöffnete Funktionen merken (nur in diesem Browser)
  var AUF = "ff-geoeffnet";
  function ladeAuf() {
    try { return JSON.parse(localStorage.getItem(AUF)) || {}; } catch (e) { return {}; }
  }
  function setzeAuf(id, an) {
    var m = ladeAuf();
    if (an) { m[id] = m[id] || new Date().toISOString().slice(0, 10); } else { delete m[id]; }
    try { localStorage.setItem(AUF, JSON.stringify(m)); } catch (e) {}
  }
  var seite = location.pathname.match(/\/funktionen\/([A-Z]+-\d+)(?:\.html)?$/);
  if (seite) setzeAuf(seite[1], true);

  // Suche und Filter auf der Startseite
  var search = document.getElementById("suche");
  if (!search) return;
  var filter = "alle";
  function apply() {
    var q = search.value.trim().toLowerCase();
    var groups = document.querySelectorAll("[data-gruppe]");
    for (var g = 0; g < groups.length; g++) {
      var items = groups[g].querySelectorAll("li");
      var visible = 0;
      for (var i = 0; i < items.length; i++) {
        var li = items[i];
        var okText = !q || li.textContent.toLowerCase().indexOf(q) !== -1;
        var okFilter = filter === "alle" || li.getAttribute("data-status") === filter;
        li.style.display = okText && okFilter ? "" : "none";
        if (okText && okFilter) visible++;
      }
      groups[g].style.display = visible ? "" : "none";
      if (groups[g].tagName === "DETAILS") groups[g].open = !!q && visible > 0;
    }
  }
  function zeigeAuf() {
    var m = ladeAuf();
    var lis = document.querySelectorAll("li[data-id]");
    var auf = 0, gesamt = 0;
    for (var i = 0; i < lis.length; i++) {
      var an = !!m[lis[i].getAttribute("data-id")];
      lis[i].classList.toggle("auf", an);
      var knopf = lis[i].querySelector(".haken");
      if (!knopf) continue; // Eintrag in „Zuletzt hinzugefügt“
      lis[i].setAttribute("data-status", an ? "auf" : "neu");
      knopf.setAttribute("aria-pressed", an ? "true" : "false");
      gesamt++;
      if (an) auf++;
    }
    var staende = document.querySelectorAll("[data-stand]");
    for (var s = 0; s < staende.length; s++) {
      var gruppe = staende[s].closest("[data-gruppe]");
      staende[s].textContent = gruppe.querySelectorAll("li.auf").length + "/" + gruppe.querySelectorAll("li").length;
    }
    document.getElementById("n-auf").textContent = auf;
    document.querySelector('[data-zahl="auf"]').textContent = "(" + auf + ")";
    document.querySelector('[data-zahl="neu"]').textContent = "(" + (gesamt - auf) + ")";
    var balken = document.getElementById("balken");
    balken.setAttribute("aria-valuenow", auf);
    balken.firstElementChild.style.width = (gesamt ? 100 * auf / gesamt : 0) + "%";
    apply();
  }
  document.addEventListener("click", function (ev) {
    var k = ev.target.closest(".haken");
    if (!k) return;
    setzeAuf(k.closest("li").getAttribute("data-id"), k.getAttribute("aria-pressed") !== "true");
    zeigeAuf();
  });
  // pageshow: auch nach „Zurück“ aus dem Browser-Cache aktuell; storage: anderer Tab
  window.addEventListener("pageshow", zeigeAuf);
  window.addEventListener("storage", zeigeAuf);
  search.addEventListener("input", apply);
  document.addEventListener("click", function (ev) {
    var c = ev.target.closest("[data-filter]");
    if (!c) return;
    filter = c.getAttribute("data-filter");
    var chips = document.querySelectorAll("[data-filter]");
    for (var i = 0; i < chips.length; i++) {
      chips[i].setAttribute("aria-pressed", chips[i] === c ? "true" : "false");
    }
    apply();
  });
})();
