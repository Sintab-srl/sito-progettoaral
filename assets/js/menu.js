// Menu: apertura su mobile, tendine con tastiera e clic fuori; video e slide caricati solo al clic.
(function () {
  var apri = document.querySelector(".menu-apri");
  var menu = document.getElementById("menu-principale");
  if (apri && menu) {
    apri.addEventListener("click", function () {
      var aperto = apri.getAttribute("aria-expanded") === "true";
      apri.setAttribute("aria-expanded", String(!aperto));
      menu.classList.toggle("aperto", !aperto);
    });
  }
  var gruppi = document.querySelectorAll(".menu-gruppo");
  function chiudi(tranne) {
    gruppi.forEach(function (g) { if (g !== tranne) g.setAttribute("aria-expanded", "false"); });
  }
  gruppi.forEach(function (g) {
    g.addEventListener("click", function (e) {
      e.stopPropagation();
      var aperto = g.getAttribute("aria-expanded") === "true";
      chiudi(g);
      g.setAttribute("aria-expanded", String(!aperto));
    });
  });
  document.addEventListener("click", function (e) { if (!e.target.closest(".menu-voce")) chiudi(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") chiudi(); });

  // Riquadri .embed: l'iframe di YouTube/SlideShare (e i suoi cookie) solo se il visitatore lo chiede
  var ammessi = /^https:\/\/(www\.youtube-nocookie\.com\/embed\/|www\.slideshare\.net\/slideshow\/embed_code\/)/;
  document.querySelectorAll(".embed[data-src] .embed-carica").forEach(function (b) {
    b.addEventListener("click", function () {
      var box = b.parentNode, src = box.getAttribute("data-src");
      if (!ammessi.test(src)) return;
      var f = document.createElement("iframe");
      f.src = src + (src.indexOf("youtube") > -1 ? "?autoplay=1" : "");
      f.title = box.getAttribute("data-titolo") || "Contenuto incorporato";
      f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      f.allowFullscreen = true;
      box.replaceChildren(f);
    });
  });
})();
