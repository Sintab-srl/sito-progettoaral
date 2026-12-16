#!/usr/bin/env python3
"""Importa www.progettoaral.it (WordPress) nel sito Jekyll. Uso una tantum, rilanciabile.
Serve: beautifulsoup4, lxml, markdownify, pyyaml. Legge _riferimento/ (vedi README).

Fonti:
  _riferimento/api/          JSON dell'API REST (articoli, pagine, media, categorie, tag)
  _riferimento/protetti/     testo dei contenuti protetti da password o privati (dal dump bonificato)
  _riferimento/commenti.json commenti approvati (dal dump bonificato, senza email)
  ~/projects/sito-aral/build/release/site/wp-content/uploads   file già bonificati (settembre 2026);
                             quelli più recenti si scaricano dal sito vivo

Scrive:
  _posts/            articoli in Markdown, stessi indirizzi di WordPress (/AAAA/MM/GG/slug/)
  _pagine/           pagine in Markdown, con il loro permalink
  _data/categorie.yml, _data/tag.yml   nome -> slug, per le pagine /category/<slug>/ e /tag/<slug>/
  wp-content/uploads/ tutti gli allegati originali + le miniature usate nei testi
  (nginx.conf con i redirect lo genera tools/nginx.py)
"""
import html, json, os, re, shutil, subprocess, urllib.parse, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

import yaml
from bs4 import BeautifulSoup, NavigableString
from markdownify import MarkdownConverter

R = Path(__file__).resolve().parent.parent
RIF = R / "_riferimento"
LOCALE = Path.home() / "projects/sito-aral/build/release/site/wp-content/uploads"
SITO = "https://www.progettoaral.it"
HOST = re.compile(r"^https?://(www\.)?progettoaral\.it", re.I)
VECCHIO_BLOG = re.compile(r"^https?://progettoaral\.wordpress\.com", re.I)
VECCHI_FILE = re.compile(r"^https?://progettoaral\.files\.wordpress\.com", re.I)
UA = {"User-Agent": "Mozilla/5.0 (migrazione sito)"}
MANCANTI, SCARICATI = [], []


def carica(nome):
    return [x for f in sorted((RIF / "api").glob(f"{nome}-*.json")) for x in json.load(open(f))]


POSTS, PAGES, MEDIA = carica("posts"), carica("pages"), carica("media")
CAT = {c["id"]: c for c in json.load(open(RIF / "api/categories.json"))}
TAG = {t["id"]: t for t in json.load(open(RIF / "api/tags.json"))}
LINK_PER_ID = {p["id"]: HOST.sub("", p["link"]) for p in POSTS + PAGES}
PERCORSI_POST = set(LINK_PER_ID.values())


def _unico(coppie):
    """slug -> percorso, solo per gli slug che indicano un contenuto solo."""
    d = {}
    for k, v in coppie:
        d.setdefault(k, set()).add(v)
    return {k: next(iter(v)) for k, v in d.items() if len(v) == 1}


# Pagine-allegato di WordPress (/ts1/, /matematochetta/isabella/): nel sito statico portano al file
ALLEGATO_PER_PAGINA = _unico(
    [(HOST.sub("", m["link"]).rstrip("/").rsplit("/", 1)[-1], urllib.parse.unquote(m["source_url"].split("/wp-content/uploads/", 1)[1]))
     for m in MEDIA])
# Articoli e pagine citati con un percorso sbagliato (data diversa, pagina figlia senza il genitore)
CONTENUTO_PER_SLUG = _unico([(urllib.parse.unquote(p["slug"]), HOST.sub("", p["link"])) for p in POSTS + PAGES])
DATA = re.compile(r"^/\d{4}/\d{2}/\d{2}/")


# Link sbagliati che WordPress correggeva da solo indovinando l'articolo
CORREZIONI = {
    "/2021/02/16/settimana-monteroni-dal-19-al-22-gennaio-2021/": "/2021/02/16/settimana-monteroni-dal-19-gennaio-2021/",
}
# href con il titolo al posto del file (già rotti su WordPress): il file giusto, deciso a mano
HREF_SBAGLIATI = {
    "Matematochetta, 2012/2013, Villa di Villa (Mel, BL), Infanzia, Cristina Ferrone":
        "/wp-content/uploads/2013/05/i_app1_matematochetta_1213_melbl_ferrone.pdf",
}


def risolvi(path):
    """Percorso interno che non corrisponde a niente -> il contenuto o il file a cui si riferiva."""
    base, _, ancora = path.partition("#")
    if base in CORREZIONI:
        return CORREZIONI[base]
    # indirizzo giusto seguito da testo incollato per errore ("/2013/05/23/slug/Matematochetta, 2012/…")
    m = re.match(r"^(/\d{4}/\d{2}/\d{2}/[^/]+/)", base)
    if m and m.group(1) in PERCORSI_POST and base != m.group(1):
        return m.group(1)
    if base in PERCORSI_POST or not base.startswith("/") or base.startswith(("/category/", "/tag/", "/wp-content/")):
        return path
    slug = base.rstrip("/").rsplit("/", 1)[-1]
    if not slug:
        return path
    if slug in CONTENUTO_PER_SLUG and (DATA.match(base) or base.count("/") <= 2):
        return CONTENUTO_PER_SLUG[slug] + ("#" + ancora if ancora else "")
    if slug in ALLEGATO_PER_PAGINA:
        f = ALLEGATO_PER_PAGINA[slug]
        copia_upload(f)
        return "/wp-content/uploads/" + f
    return path


# ---------- file ----------
def copia_upload(p):
    """p = '2015/07/x.png' -> wp-content/uploads/... dalla copia bonificata, altrimenti dal sito vivo."""
    dest = R / "wp-content/uploads" / p
    if dest.exists():
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    src = LOCALE / p
    if not src.exists():
        # Nomi con accenti salvati "rovinati" (UTF-8 riletto come Latin-1: à -> Ã\xa0): su WordPress questi
        # link danno 404. Qui il file prende il nome giusto, quello usato nei link.
        try:
            src = LOCALE / p.encode().decode("latin1")
        except UnicodeDecodeError:
            pass
    if src.exists():
        shutil.copy2(src, dest)
    else:
        try:
            url = SITO + "/wp-content/uploads/" + urllib.parse.quote(p)
            dest.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read())
            SCARICATI.append(p)
        except Exception as e:
            MANCANTI.append(f"{p} ({e})")
            return False
    riduci(dest)
    return True


def riduci(f, lato=1800):
    """Immagini con lato lungo oltre 1800 px ridotte sul posto (le foto delle classi arrivano a 4000 px)."""
    if f.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
        return
    out = subprocess.run(["identify", "-format", "%w %h", str(f) + "[0]"], capture_output=True, text=True).stdout.split()
    if len(out) == 2 and max(map(int, out)) > lato:
        subprocess.run(["magick", str(f), "-resize", f"{lato}x{lato}>", "-quality", "85", str(f)], check=True)


def locale(url):
    """Indirizzo del sito vecchio (anche del vecchio blog su wordpress.com) -> percorso locale."""
    if not url:
        return url
    url = html.unescape(url.strip())
    if url in HREF_SBAGLIATI:
        return HREF_SBAGLIATI[url]
    if url.startswith("//"):
        url = "https:" + url
    if VECCHI_FILE.match(url):
        p = urllib.parse.unquote(VECCHI_FILE.sub("", url).split("?")[0])
        if (LOCALE / p.lstrip("/")).exists() or (R / "wp-content/uploads" / p.lstrip("/")).exists():
            copia_upload(p.lstrip("/"))
            return "/wp-content/uploads" + p
        return url
    if VECCHIO_BLOG.match(url):
        resto = VECCHIO_BLOG.sub("", url) or "/"
        cand = resto.split("#")[0].split("?")[0]
        cand = cand if cand.endswith("/") else cand + "/"
        cand = risolvi(cand)
        return cand if cand in PERCORSI_POST or cand == "/" or cand.startswith("/wp-content/") else url
    if not HOST.match(url):
        return url
    path = HOST.sub("", url) or "/"
    m = re.match(r"^/?\?(?:p|page_id)=(\d+)", path)
    if m and int(m.group(1)) in LINK_PER_ID:
        return LINK_PER_ID[int(m.group(1))]
    p = urllib.parse.unquote(path.split("?")[0].split("#")[0])
    if p.startswith("/wp-content/uploads/"):
        copia_upload(p[len("/wp-content/uploads/"):])
        return p + ("#" + path.split("#", 1)[1] if "#" in path else "")
    return risolvi(path)


# ---------- pulizia HTML ----------
TIENI = {"href", "src", "alt", "colspan", "rowspan", "title"}


def iframe(soup, src, rapporto, titolo, link, testo_link):
    """Riquadro "carica al clic": l'iframe (e i cookie di YouTube/SlideShare) arriva solo se il visitatore
    lo chiede. Lo crea assets/js/menu.js; senza JavaScript resta il link sotto."""
    servizio = "YouTube" if "youtube" in src else "SlideShare"
    box = soup.new_tag("div", attrs={"class": "embed", "style": f"aspect-ratio:{rapporto}", "data-src": src,
                                      "data-titolo": titolo})
    b = soup.new_tag("button", attrs={"type": "button", "class": "embed-carica"})
    b.string = f"Carica {'il video' if servizio == 'YouTube' else 'le slide'} da {servizio}"
    box.append(b)
    p = soup.new_tag("p", attrs={"class": "embed-link"})
    a = soup.new_tag("a", href=link)
    a.string = testo_link
    p.append(a)
    return box, p


def incorporamenti(soup):
    """Riquadri .aral-embed (generati dal plugin, nascosti dal blocco cookie) e iframe grezzi -> iframe puliti."""
    for d in soup.select("div.aral-embed"):
        a = d.select_one("p a[href]")
        if not a:
            d.decompose()
            continue
        href = a["href"]
        m = re.search(r"[?&]v=([\w-]{6,})", href)
        if "youtube" in " ".join(d.get("class", [])) and m:
            box, p = iframe(soup, f"https://www.youtube-nocookie.com/embed/{m.group(1)}", "16/9", "Video YouTube",
                            href, "Guarda il video su YouTube")
        else:
            st = d.find("div", style=re.compile("aspect-ratio"))
            r = re.search(r"aspect-ratio:\s*([\d/ ]+)", st["style"]).group(1).strip() if st else "476/400"
            box, p = iframe(soup, href, r, "Presentazione su SlideShare", href, "Apri le slide su SlideShare")
        d.insert_before(box)
        d.insert_before(p)
        d.decompose()
    for f in soup.find_all("iframe"):
        src = html.unescape(f.get("src", ""))
        if src.startswith("//"):
            src = "https:" + src
        m = re.search(r"youtube(?:-nocookie)?\.com/embed/([\w-]{6,})", src)
        if m:
            box, p = iframe(soup, f"https://www.youtube-nocookie.com/embed/{m.group(1)}", "16/9", "Video YouTube",
                            f"https://www.youtube.com/watch?v={m.group(1)}", "Guarda il video su YouTube")
        elif "slideshare.net" in src:
            src = src.split("?")[0]
            box, p = iframe(soup, src, "476/400", "Presentazione su SlideShare", src, "Apri le slide su SlideShare")
        else:
            continue
        f.insert_before(box)
        f.insert_before(p)
        f.decompose()


def accordion(soup):
    """collapse-magic (.claps-toggle-text) -> <details>, che funziona senza JavaScript."""
    for d in soup.select("div.claps-toggle-text"):
        det = soup.new_tag("details")
        s = soup.new_tag("summary")
        s.string = html.unescape(d.get("data-title", "Leggi tutto"))
        det.append(s)
        inner = d.select_one(".claps-text-inner") or d
        for c in list(inner.contents):
            det.append(c.extract())
        d.replace_with(det)


def pulisci(soup):
    for t in soup(["script", "style", "noscript", "form", "link", "meta"]):
        t.decompose()
    for t in soup.select(".pasw2015cookies_block"):
        t.decompose()
    incorporamenti(soup)
    accordion(soup)
    for t in soup.find_all(True):
        cls = t.get("class") or []
        attrs = {k: v for k, v in t.attrs.items() if k in TIENI}
        if t.name == "iframe":  # iframe di altri servizi: restano solo come link
            a = soup.new_tag("a", href=t.get("src", ""))
            a.string = t.get("title") or "Contenuto incorporato"
            t.replace_with(a)
            continue
        if t.name == "div" and "embed" in cls:
            attrs = {k: v for k, v in t.attrs.items() if k in ("class", "style", "data-src", "data-titolo")}
        if t.name == "button" and "embed-carica" in cls:
            attrs = {"type": "button", "class": "embed-carica"}
        if t.name == "p" and "embed-link" in cls:
            attrs["class"] = "embed-link"
        if t.name == "img" and any(c in ("alignleft", "alignright") for c in cls):
            attrs["class"] = "a-sinistra" if "alignleft" in cls else "a-destra"
        t.attrs = attrs
        if t.name in ("a", "img") and (t.get("href") or t.get("src")):
            k = "href" if t.name == "a" else "src"
            t[k] = locale(t[k])
        if t.name == "a" and t.get("href", "").startswith("http"):
            t["rel"] = "noopener"
    for t in soup.find_all(["span", "font", "u"]):
        t.unwrap()
    # a capo in fondo o in testa a corsivi/grassetti: fuori dal tag, altrimenti il Markdown diventa "*testo\*"
    for gruppo in (("em", "i"), ("strong", "b")):  # corsivo dentro corsivo: uno solo
        for t in soup.find_all(list(gruppo)):
            if t.find_parent(list(gruppo)):
                t.unwrap()

    def vuoto(n):
        return isinstance(n, NavigableString) and not n.strip()

    for t in reversed(soup.find_all(["em", "i", "strong", "b"])):  # dall'interno verso l'esterno
        while t.contents and (vuoto(t.contents[-1]) or getattr(t.contents[-1], "name", None) == "br"):
            t.insert_after(t.contents[-1].extract())
        while t.contents and (vuoto(t.contents[0]) or getattr(t.contents[0], "name", None) == "br"):
            t.insert_before(t.contents[0].extract())
        if not t.get_text(strip=True) and not t.find(["img", "br"]):
            t.unwrap()
    # <h3></h3> vuoti e paragrafi con solo &nbsp;
    for t in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p"]):
        if not t.get_text(strip=True) and not t.find(["img", "iframe", "a"]):
            t.decompose()
    return soup


class Conv(MarkdownConverter):
    def convert_iframe(self, el, text, parent_tags=None, **kw):
        return "\n\n" + str(el) + "\n\n"

    def convert_div(self, el, text, parent_tags=None, **kw):
        if "embed" in (el.get("class") or []):
            return "\n\n" + str(el) + "\n\n"
        return super().convert_div(el, text, parent_tags=parent_tags, **kw) if hasattr(super(), "convert_div") else text

    def convert_p(self, el, text, parent_tags=None, **kw):
        if "embed-link" in (el.get("class") or []):
            return "\n\n" + str(el) + "\n\n"
        return super().convert_p(el, text, parent_tags=parent_tags, **kw)

    def convert_details(self, el, text, parent_tags=None, **kw):
        return "\n\n" + str(el) + "\n\n"

    def convert_table(self, el, text, parent_tags=None, **kw):
        return "\n\n" + str(el) + "\n\n"

    def convert_img(self, el, text, parent_tags=None, **kw):
        if el.get("class"):  # immagini affiancate al testo: restano HTML per tenere l'allineamento
            return str(el)
        return super().convert_img(el, text, parent_tags=parent_tags, **kw)

    def convert_figcaption(self, el, text, parent_tags=None, **kw):
        return f"\n\n*{text.strip()}*\n\n" if text.strip() else ""


def md(h):
    out = Conv(heading_style="ATX", bullets="-", strong_em_symbol="*", escape_underscores=False,
               escape_asterisks=False, escape_misc=False, newline_style="backslash").convert(h)
    out = re.sub(r"[ \t]+\n", "\n", out)
    # a capo alla fine di un paragrafo: in kramdown resterebbe una "\" visibile
    out = re.sub(r"\\\n(?=\s*\n|\s*$)", "\n", out)
    out = re.sub(r"\\$", "", out.rstrip())
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    return out + "\n"


def q(s):
    return json.dumps(s, ensure_ascii=False)


def titolo(p):
    return html.unescape(BeautifulSoup(p["title"]["rendered"], "lxml").get_text()).strip()


def data(p):
    """Data e ora come le mostrava WordPress (campo "date", usato anche negli indirizzi), con il fuso di Roma
    di quel giorno. Non si usa date_gmt: negli articoli vecchi coincide con date e sposterebbe di un giorno
    gli articoli scritti dopo le 22."""
    d = datetime.fromisoformat(p["date"])
    off = int(ZoneInfo("Europe/Rome").utcoffset(d).total_seconds() // 60)
    return d, f"{'+' if off >= 0 else '-'}{abs(off) // 60:02d}{abs(off) % 60:02d}"


def corpo(h):
    soup = BeautifulSoup(h, "lxml")
    return md(pulisci(soup).body.decode_contents() if soup.body else "")


def testo_protetto(pid):
    f = RIF / "protetti" / f"{pid}.html"
    return f.read_text() if f.exists() else ""


# ---------- articoli ----------
def articoli():
    commenti = {}
    for c in json.load(open(RIF / "commenti.json")):
        commenti.setdefault(int(c["post"]), []).append(c)
    for p in POSTS:
        d, off = data(p)
        slug = urllib.parse.unquote(p["slug"])
        cats = [html.unescape(CAT[c]["name"]) for c in p["categories"] if c in CAT and c != 1]
        tags = [html.unescape(TAG[t]["name"]) for t in p["tags"] if t in TAG]
        fm = {"title": titolo(p), "date": f"{d:%Y-%m-%d %H:%M:%S} {off}", "categories": cats}
        if tags:
            fm["tags"] = tags
        link = HOST.sub("", p["link"])
        atteso = f"/{d:%Y/%m/%d}/{slug}/"
        if link != atteso:
            fm["permalink"] = link
        if p["featured_media"]:
            m = next((m for m in MEDIA if m["id"] == p["featured_media"]), None)
            if m:
                fm["image"] = locale(m["source_url"])
        if p["content"].get("protected"):
            # Protetto da password su WordPress: il testo resta in _riferimento/protetti/, fuori dal repository
            fm["riservato"] = True
            testo = ""
        else:
            testo = corpo(p["content"]["rendered"])
        if p["id"] in commenti:
            fm["commenti"] = [{"autore": c["autore"], "data": c["data"][:10],
                               "testo": BeautifulSoup(c["testo"], "lxml").get_text("\n").strip()}
                              for c in sorted(commenti[p["id"]], key=lambda c: c["data"])]
        righe = ["---"] + [f"{k}: {q(v)}" for k, v in fm.items() if k != "commenti"]
        if "commenti" in fm:
            righe.append(yaml.safe_dump({"commenti": fm["commenti"]}, allow_unicode=True, sort_keys=False, width=1000).strip())
        righe.append("---")
        (R / "_posts" / f"{d:%Y-%m-%d}-{slug}.md").write_text("\n".join(righe) + "\n" + testo)
    print("articoli:", len(POSTS))


# ---------- pagine ----------
PRIVATE = {4517: ("Percorsi di Formazione in Rete (PFR)", "percorsi-di-formazione-in-rete-pfr")}


def pagine():
    for p in PAGES:
        if HOST.sub("", p["link"]) == "/":
            continue  # la home è index.html, il suo testo è in _data/home.yml
        link = HOST.sub("", p["link"])
        fm = {"title": titolo(p), "permalink": link}
        if p["content"].get("protected"):
            fm["riservato"] = True
            testo = ""
        else:
            testo = corpo(p["content"]["rendered"])
        nome = link.strip("/").replace("/", "--") or "home"
        (R / "_pagine" / f"{nome}.md").write_text("---\n" + "\n".join(f"{k}: {q(v)}" for k, v in fm.items()) + "\n---\n" + testo)
    for pid, (t, slug) in PRIVATE.items():  # pagina privata: solo un segnaposto, il testo resta in _riferimento/
        (R / "_pagine" / f"{slug}.md").write_text(f"---\ntitle: {q(t)}\npermalink: /{slug}/\nriservato: true\n---\n")
        LINK_PER_ID[pid] = f"/{slug}/"
    print("pagine:", len(PAGES))


# ---------- tassonomie, allegati, redirect ----------
def tassonomie():
    def lista(D, salta=()):
        return [{"nome": html.unescape(x["name"]), "slug": urllib.parse.unquote(x["slug"]), "id": x["id"]}
                for x in sorted(D.values(), key=lambda x: html.unescape(x["name"]).lower()) if x["id"] not in salta]
    yaml.safe_dump(lista(CAT, salta=(1,)), open(R / "_data/categorie.yml", "w"), allow_unicode=True, sort_keys=False)
    yaml.safe_dump(lista(TAG), open(R / "_data/tag.yml", "w"), allow_unicode=True, sort_keys=False)


def allegati():
    for m in MEDIA:
        copia_upload(urllib.parse.unquote(m["source_url"].split("/wp-content/uploads/", 1)[1]))
    print("allegati:", len(MEDIA))



if __name__ == "__main__":
    for d in ("_posts", "_pagine"):
        for f in (R / d).glob("*.md"):
            f.unlink()
    articoli()
    pagine()
    tassonomie()
    allegati()
    for u in ("2015/07/cropped-banner-web.png", "2020/04/Trenino4Vagoni.png", "2013/03/slide0112_image001.jpg",
              "2023/12/Screenshot-2023-12-04-alle-17.56.55.png", "2026/01/Screenshot-2026-01-23-alle-19.25.38.png",
              "2024/12/Carte-UGUALE.jpeg", "2021/12/Facebook_logo_square.png"):
        copia_upload(u)

    print("scaricati dal sito vivo:", len(SCARICATI))
    if MANCANTI:
        print("FILE NON TROVATI:", *MANCANTI, sep="\n  ")
