// Ricerca nel browser su /cerca.json (titolo, categorie, inizio del testo). Nessun servizio esterno.
(function () {
  var input = document.getElementById("q"), lista = document.getElementById("risultati"), esito = document.getElementById("esito");
  var dati = null;
  function norm(s) { return (s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
  function data(d) {
    if (!d) return "";
    var m = ["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"];
    var p = d.split("-"); return +p[2] + " " + m[+p[1] - 1] + " " + p[0];
  }
  function cerca() {
    var q = norm(input.value.trim());
    lista.replaceChildren();
    if (!q) { esito.textContent = ""; return; }
    var parole = q.split(/\s+/);
    var trovati = dati.map(function (r) {
      var t = norm(r.t), resto = norm(r.c + " " + r.x), punti = 0;
      for (var i = 0; i < parole.length; i++) {
        var w = parole[i];
        if (t.indexOf(w) > -1) punti += 3; else if (resto.indexOf(w) > -1) punti += 1; else return null;
      }
      return { r: r, p: punti };
    }).filter(Boolean).sort(function (a, b) { return b.p - a.p || (b.r.d > a.r.d ? 1 : -1); });
    esito.textContent = trovati.length ? trovati.length + (trovati.length === 1 ? " risultato" : " risultati") : "Nessun risultato. Prova con un'altra parola.";
    trovati.slice(0, 200).forEach(function (x) {
      var li = document.createElement("li"); li.className = "riga";
      var t = document.createElement("time"); t.textContent = data(x.r.d);
      var a = document.createElement("a"); a.className = "riga-titolo"; a.href = x.r.u; a.textContent = x.r.t;
      var c = document.createElement("span"); c.className = "riga-cat"; c.textContent = x.r.c;
      li.append(t, a, c); lista.appendChild(li);
    });
  }
  var q0 = new URLSearchParams(location.search).get("q");
  if (q0) input.value = q0;
  esito.textContent = "Caricamento dell'indice…";
  fetch("/cerca.json").then(function (r) { return r.json(); }).then(function (j) {
    dati = j; esito.textContent = ""; cerca();
    var timer; input.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(cerca, 150); });
  }).catch(function () { esito.textContent = "Non riesco a caricare l'indice di ricerca."; });
  input.form.addEventListener("submit", function (e) { e.preventDefault(); history.replaceState(null, "", "?q=" + encodeURIComponent(input.value)); cerca(); });
})();
