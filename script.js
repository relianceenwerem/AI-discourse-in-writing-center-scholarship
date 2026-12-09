// Progressive enhancement only: the page is complete without this file.
(function () {
  "use strict";
  document.documentElement.classList.remove("no-js");

  // ---- Sortable tables ------------------------------------------------------
  document.querySelectorAll("table.sortable").forEach(function (table) {
    var headers = Array.prototype.slice.call(table.querySelectorAll("thead th"));
    var live = document.createElement("p");
    live.className = "visually-hidden";
    live.setAttribute("aria-live", "polite");
    table.parentNode.insertAdjacentElement("afterend", live);

    headers.forEach(function (th, col) {
      var btn = th.querySelector("button");
      if (!btn) return;
      btn.addEventListener("click", function () {
        var isNum = btn.dataset.sort === "num";
        var current = th.getAttribute("aria-sort");
        // Numbers sort high-to-low first; text A-Z first.
        var dir = current === "none" ? (isNum ? "descending" : "ascending")
                : current === "ascending" ? "descending" : "ascending";
        headers.forEach(function (h) { h.setAttribute("aria-sort", "none"); });
        th.setAttribute("aria-sort", dir);

        var tbody = table.tBodies[0];
        var rows = Array.prototype.slice.call(tbody.rows);
        rows.sort(function (a, b) {
          var ca = a.cells[col], cb = b.cells[col];
          var r;
          if (isNum) r = Number(ca.dataset.value) - Number(cb.dataset.value);
          else r = ca.textContent.trim().localeCompare(cb.textContent.trim(), undefined, { sensitivity: "base" });
          return dir === "ascending" ? r : -r;
        });
        rows.forEach(function (r) { tbody.appendChild(r); });
        live.textContent = "Table sorted by " + btn.textContent.trim() + ", " + dir + ".";
      });
    });
  });

  // ---- Chart tooltips (mouse only; the same values are on-screen and in tables) ----
  var tip = document.getElementById("tooltip");
  if (!tip) return;
  document.querySelectorAll(".chart [data-tip]").forEach(function (mark) {
    mark.addEventListener("mouseenter", function () {
      tip.textContent = mark.getAttribute("data-tip");
      tip.hidden = false;
      // Remove the native <title> tooltip while ours is showing.
      var t = mark.querySelector("title");
      if (t) { mark.dataset.title = t.textContent; t.textContent = ""; }
    });
    mark.addEventListener("mousemove", function (ev) {
      var x = ev.clientX + 14, y = ev.clientY + 14;
      var w = tip.offsetWidth, h = tip.offsetHeight;
      if (x + w > window.innerWidth - 8) x = ev.clientX - w - 14;
      if (y + h > window.innerHeight - 8) y = ev.clientY - h - 14;
      tip.style.left = x + "px";
      tip.style.top = y + "px";
    });
    mark.addEventListener("mouseleave", function () {
      tip.hidden = true;
      var t = mark.querySelector("title");
      if (t && mark.dataset.title) t.textContent = mark.dataset.title;
    });
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") tip.hidden = true;
  });
})();
