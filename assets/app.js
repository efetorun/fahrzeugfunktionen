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
    }
  }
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
