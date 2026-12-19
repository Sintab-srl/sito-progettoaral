#!/usr/bin/env python3
"""Genera nginx.conf: redirect dai vecchi indirizzi WordPress (ID, pagine-allegato, archivi) + regole del sito.
Legge _riferimento/api/ (vedi tools/importa.py). Rilanciare dopo un nuovo import."""
import glob, json, os, re, unicodedata, urllib.parse
from pathlib import Path

R = Path(__file__).resolve().parent.parent
HOST = re.compile(r"^https?://(www\.)?progettoaral\.it")


def carica(n):
    return [x for f in sorted(glob.glob(str(R / f"_riferimento/api/{n}-*.json"))) for x in json.load(open(f))]


posts, pages, media = carica("posts"), carica("pages"), carica("media")
ids = {p["id"]: HOST.sub("", p["link"]) for p in posts + pages}
ids[4517] = "/percorsi-di-formazione-in-rete-pfr/"  # pagina privata, ora segnaposto
contenuti = set(ids.values())
allegati_id, allegati_uri = {}, {}
for m in media:
    f = "/wp-content/uploads/" + m["source_url"].split("/wp-content/uploads/", 1)[1]
    allegati_id[m["id"]] = f
    pagina = urllib.parse.unquote(HOST.sub("", m["link"]))
    if pagina not in contenuti and pagina != "/":
        allegati_uri[pagina] = f


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


mappa_id = "\n".join(f"    {i} {u};" for i, u in sorted(ids.items()))
mappa_att = "\n".join(f"    {i} {q(u)};" for i, u in sorted(allegati_id.items()))
# Allegati con lettere accentate scomposte nel nome (es. "a" + accento, file caricati da Mac): i link degli
# articoli usano quella forma, ma la sitemap e chi riscrive il link usano la forma composta ("à") -> 301
scomposti = []
for cartella, _, nomi in os.walk(R / "wp-content/uploads"):
    for nome in nomi:
        if unicodedata.normalize("NFC", nome) != nome:
            vero = "/" + str(Path(cartella, nome).relative_to(R))
            scomposti.append((unicodedata.normalize("NFC", vero), urllib.parse.quote(vero)))
regole_nfc = "\n".join(f"    location = {q(a)} {{ return 301 {b}; }}" for a, b in sorted(scomposti))

mappa_uri = "\n".join(f"    {q(k)} {q(v)};" for k, v in sorted(allegati_uri.items()))

conf = f"""# Generato da tools/nginx.py: non modificare a mano le mappe, rilanciare lo script.

map_hash_bucket_size 256;
map_hash_max_size 8192;

# /?p=ID e /?page_id=ID (link brevi di WordPress) -> nuovo indirizzo
map $arg_p$arg_page_id $wp_id {{
    default "";
{mappa_id}
}}

# /?attachment_id=ID -> file
map $arg_attachment_id $wp_allegato {{
    default "";
{mappa_att}
}}

# Pagine-allegato di WordPress (/ts1/, /2013/03/30/articolo/immagine/) -> file
map $uri $pagina_allegato {{
    default "";
{mappa_uri}
}}

# Domini di anteprima (es. anteprima-progettoaral.sintab.it): non indicizzati; solo il dominio vero sì
map $host $robots_host {{
    default "noindex, nofollow";
    www.progettoaral.it "";
    progettoaral.it "";
}}

server {{
    listen 80;
    server_name _;
    root /usr/share/nginx/html;
    index index.html;
    absolute_redirect off;
    charset utf-8;

    error_page 404 /404.html;

    location = / {{
        if ($wp_id) {{ return 301 $wp_id; }}
        if ($wp_allegato) {{ return 301 $wp_allegato; }}
        if ($arg_s) {{ return 301 /cerca/?q=$arg_s; }}
        try_files /index.html =404;
    }}

    location / {{
        if ($pagina_allegato) {{ return 301 $pagina_allegato; }}
        try_files $uri $uri/index.html =404;
    }}

    # Pannello del CMS: non indicizzato; senza barra finale Decap cercherebbe /config.yml
    location = /admin {{ return 301 /admin/; }}
    location ^~ /admin/ {{
        add_header X-Robots-Tag "noindex" always;
        try_files $uri $uri/index.html =404;
    }}

{regole_nfc}

    # Allegati di WordPress: stessi percorsi di prima (diari e schede sono linkati anche da fuori)
    location ^~ /wp-content/uploads/ {{
        expires 30d;
        add_header Cache-Control "public";
        add_header X-Robots-Tag $robots_host always;
        try_files $uri =404;
    }}

    # Paginazione di WordPress: un archivio è una pagina sola
    # solo categorie e tag (il percorso tornato indietro è limitato a caratteri sicuri: niente "//" né "\\")
    location ~ "^(?<base>/(?:category|tag)/[A-Za-z0-9_%-]+)/page/\\d+/?$" {{ return 301 $base/; }}
    location ~ ^(/.*)?/page/\\d+/?$ {{ return 301 /archivio/; }}

    # Categorie annidate di WordPress (/category/padre/figlia/) -> /category/figlia/
    location ~ "^/category/(?:[A-Za-z0-9_%-]+/)+(?<slug>[A-Za-z0-9_%-]+)/?$" {{ return 301 /category/$slug/; }}
    location ~ ^/category/senza-categoria/?$ {{ return 301 /archivio/; }}
    # Gallerie del plugin Photo Gallery (c'era solo una galleria di prova)
    location ~ ^/bwg_gallery(/|$) {{ return 301 /; }}
    # Pagine inglesi del vecchio sito: ora nella versione inglese (/en/)
    location ~ ^/aral-project/?$ {{ return 301 /en/; }}
    location ~ ^/project-history/?$ {{ return 301 /en/project-history/; }}

    # Archivi per data (/2015/, /2015/05/, /2015/05/15/) -> archivio, all'anno giusto
    location ~ "^/(?<anno>\\d{{4}})(/\\d{{2}}){{0,2}}/?$" {{ return 301 /archivio/#a$anno; }}

    # Autori, feed e indirizzi tecnici di WordPress
    location ~ ^/author(/|$) {{ return 301 /archivio/; }}
    location ~ "^/(.+/)?feed/?$" {{ return 301 /archivio/; }}
    location ~ ^/wp-sitemap.*\\.xml$ {{ return 301 /sitemap.xml; }}
    location ~ ^/(comments|wp-admin|wp-login\\.php|xmlrpc\\.php|wp-json|wp-includes|wp-content/(plugins|themes)|sitemap_index\\.xml)(/|$) {{
        return 301 /;
    }}

    location ~* \\.(?:css|js|woff2?|svg|png|jpe?g|gif|webp|avif|ico)$ {{
        expires 7d;
        add_header Cache-Control "public";
        add_header X-Robots-Tag $robots_host always;
        try_files $uri =404;
    }}

    gzip on;
    gzip_types text/css application/javascript image/svg+xml application/json application/xml;
    server_tokens off;
    add_header X-Content-Type-Options nosniff always;
    add_header Referrer-Policy strict-origin-when-cross-origin always;
    add_header X-Robots-Tag $robots_host always;
}}
"""
(R / "nginx.conf").write_text(conf)
print("id:", len(ids), "allegati per id:", len(allegati_id), "pagine-allegato:", len(allegati_uri))
