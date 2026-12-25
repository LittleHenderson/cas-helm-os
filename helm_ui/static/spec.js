(function () {
  var root = document.documentElement;
  var meta = document.getElementById("themecolor");
  var btnT = document.getElementById("btnTheme");
  function setTheme(t) {
    root.setAttribute("data-theme", t);
    if (meta) meta.content = (t === "dark") ? "#0B0D11" : "#F5F4EF";
    if (btnT) btnT.textContent = (t === "dark") ? "\u2600" : "\u263E";
    try { localStorage.setItem("helm_spec_theme_v2", t); } catch (_) {}
  }
  var saved = null;
  try { saved = localStorage.getItem("helm_spec_theme_v2"); } catch (_) {}
  if (saved === "dark" || saved === "light") setTheme(saved);
  else setTheme("dark");
  if (btnT) btnT.addEventListener("click", function () {
    setTheme(root.getAttribute("data-theme") === "dark" ? "light" : "dark");
  });

  var lb = document.getElementById("specLb");
  var lbImg = document.getElementById("specLbImg");
  var lbCap = document.getElementById("specLbCap");
  document.querySelectorAll(".g-item").forEach(function (el) {
    el.addEventListener("click", function () {
      lbImg.src = el.getAttribute("data-full") || "";
      lbCap.textContent = el.getAttribute("data-cap") || "";
      lb.classList.add("open");
    });
  });
  lb.addEventListener("click", function () { lb.classList.remove("open"); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") lb.classList.remove("open"); });

  var activeFilter = "all";
  var searchEl = document.getElementById("capSearch");
  var countEl = document.getElementById("capVisibleCount");
  var cards = Array.prototype.slice.call(document.querySelectorAll(".cap-card"));
  var pills = Array.prototype.slice.call(document.querySelectorAll(".cap-pill"));
  var pillarHs = Array.prototype.slice.call(document.querySelectorAll(".cap-pillar-h"));

  function applyCapFilter() {
    if (!cards.length) return;
    var q = searchEl ? searchEl.value.trim().toLowerCase() : "";
    var visibleByPillar = {};
    var shown = 0;
    cards.forEach(function (card) {
      var cat = card.getAttribute("data-cat") || "";
      var isLocal = card.getAttribute("data-local") === "true";
      var isVal = card.getAttribute("data-validated") === "true";
      var okCat = true;
      if (activeFilter === "local") okCat = isLocal;
      else if (activeFilter === "validated") okCat = isVal;
      else if (activeFilter !== "all") okCat = (cat === activeFilter);
      var okQ = !q || card.textContent.toLowerCase().indexOf(q) !== -1;
      var show = okCat && okQ;
      card.classList.toggle("hidden", !show);
      if (show) {
        shown += 1;
        visibleByPillar[cat] = (visibleByPillar[cat] || 0) + 1;
      }
    });
    pillarHs.forEach(function (ph) {
      var p = ph.getAttribute("data-pillar") || "";
      ph.classList.toggle("hidden", !visibleByPillar[p]);
    });
    if (countEl) {
      countEl.textContent = "Showing " + shown + " of " + cards.length + " capabilities";
    }
  }

  pills.forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeFilter = btn.getAttribute("data-filter") || "all";
      pills.forEach(function (b) { b.classList.toggle("active", b === btn); });
      applyCapFilter();
    });
  });
  if (searchEl) searchEl.addEventListener("input", applyCapFilter);

  /* Watch-and-Listen Hero CTA + Deep Proof Drawer Controls */
  var btnTour = document.getElementById("btnStartSpecTour");
  if (btnTour) {
    btnTour.addEventListener("click", function () {
      var theater = document.getElementById("sec-what");
      if (theater) theater.scrollIntoView({ behavior: "smooth", block: "start" });
      if (window.HELMVisualStory && typeof window.HELMVisualStory.startTour === "function") {
        window.HELMVisualStory.startTour();
      }
    });
  }

  var deepDrawers = Array.prototype.slice.call(document.querySelectorAll("details.deep-spec-drawer"));
  var btnAll = document.getElementById("btnToggleAllDeep");
  function syncToggleAllLabel() {
    if (!btnAll || !deepDrawers.length) return;
    var anyClosed = deepDrawers.some(function (d) { return !d.open; });
    btnAll.textContent = anyClosed ? "Expand All Deep Proofs \u25BE" : "Collapse All Deep Proofs \u25B4";
  }
  if (btnAll && deepDrawers.length) {
    btnAll.addEventListener("click", function () {
      var openAll = deepDrawers.some(function (d) { return !d.open; });
      deepDrawers.forEach(function (d) { d.open = openAll; });
      syncToggleAllLabel();
    });
    deepDrawers.forEach(function (d) {
      d.addEventListener("toggle", syncToggleAllLabel);
    });
    syncToggleAllLabel();
  }

  function openTargetDrawer(hashStr) {
    if (!hashStr || hashStr.length < 2) return;
    var id = hashStr.charAt(0) === "#" ? hashStr.slice(1) : hashStr;
    var target = document.getElementById(id);
    if (!target) return;
    var dr = target.closest ? target.closest("details.deep-spec-drawer") : null;
    if (dr) {
      dr.open = true;
      syncToggleAllLabel();
    }
    setTimeout(function () {
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    }, 40);
  }

  document.querySelectorAll('.toc a[href^="#"]').forEach(function (a) {
    a.addEventListener("click", function (ev) {
      var href = a.getAttribute("href") || "";
      if (href && href !== "#sec-what") {
        ev.preventDefault();
        try { history.replaceState(null, "", href); } catch (_) {}
        openTargetDrawer(href);
      }
    });
  });

  window.addEventListener("hashchange", function () {
    if (location.hash && location.hash !== "#sec-what") openTargetDrawer(location.hash);
  });
  if (location.hash && location.hash !== "#sec-what") {
    openTargetDrawer(location.hash);
  }
})();
