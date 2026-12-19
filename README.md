# Progetto ArAl – sito Jekyll

Nuova versione di www.progettoaral.it, prima su WordPress (tema Pasw2015), ora sito statico Jekyll
con pannello Decap CMS per scrivere articoli e pagine. Tutti i contenuti del vecchio sito sono importati:
943 articoli, 63 pagine, 1360 allegati, categorie, tag e commenti approvati.

## Anteprima in locale

```bash
bundle install
bundle exec jekyll serve --port 4015 --livereload --livereload-port 35742   # http://localhost:4015
PORT=8083 MODE=git npx decap-server            # pannello: http://localhost:4015/admin/
```

In locale il pannello scrive direttamente sui file del disco (`local_backend` in `admin/config.yml`).

## Struttura

| Percorso | Contenuto |
|---|---|
| `_posts/` | articoli (`AAAA-MM-GG-slug.md`); indirizzo `/AAAA/MM/GG/slug/` come su WordPress |
| `_pagine/` | pagine fisse; l'indirizzo è nel campo `permalink` |
| `_data/menu.yml` | menu in alto, schede "Esplora" della home, barra laterale delle sezioni |
| `_data/home.yml` | testi e riquadri "In evidenza" della home (modificabili dal pannello) |
| `_data/categorie.yml`, `_data/tag.yml` | elenco di categorie e tag; `_plugins/archivi.rb` crea `/category/<slug>/` e `/tag/<slug>/` |
| `wp-content/uploads/` | allegati di WordPress con gli stessi percorsi di prima |
| `assets/uploads/` | file caricati dal pannello |
| `admin/` | Decap CMS |
| `nginx.conf` | server di produzione, con i redirect dai vecchi indirizzi (generato da `tools/nginx.py`) |

Contenuti riservati: 3 articoli protetti da password e la pagina privata "Percorsi di Formazione in Rete"
sono pubblicati con `riservato: true` (titolo e avviso, senza testo). Il testo originale è in
`_riferimento/protetti/` (fuori dal repository).

Video YouTube e slide SlideShare non si caricano da soli: compare un riquadro "Carica il video",
così nessun cookie esterno parte senza un clic (niente banner dei cookie).

## Reimportare da WordPress

```bash
python3 tools/importa.py     # rigenera _posts, _pagine, _data/categorie.yml, _data/tag.yml, copia gli allegati
python3 tools/nginx.py       # rigenera nginx.conf (redirect ?p=, ?page_id=, ?attachment_id=, pagine-allegato)
bundle exec jekyll build && python3 tools/check_links.py
```

L'import legge `_riferimento/api/` (export della REST API di WordPress) e gli allegati da
`~/projects/sito-aral/build/release/site/wp-content/uploads`. Sovrascrive articoli e pagine:
non va più rilanciato quando si comincia a scrivere dal pannello.

`check_links.py` oggi segnala 9 link interni mancanti: erano già rotti sul sito WordPress
(articoli e categorie cancellati, un `/wp-conten` troncato).

## Pannello (Decap CMS)

- Online: `/admin/`, login con GitHub tramite il servizio OAuth condiviso `cms-auth.sintab.it`
  (repo `Sintab-srl/cms-oauth`; aggiungere l'origine del sito in `ALLOWED_ORIGINS`).
- Flusso editoriale: ogni articolo o pagina nuova è una pull request; la redazione la approva e la pubblica.
- Articoli: titolo, data, categorie (dall'elenco), tag, immagine, testo, allegati.
- Pagine: titolo, indirizzo, testo. Le voci del menu si cambiano in `_data/menu.yml`.
- Home: testi e riquadri in evidenza.

## Pubblicazione

Online su www.progettoaral.it dal 2026-12-19: app Coolify `sito-progettoaral` (progetto "Siti statici"),
repository pubblico `Sintab-srl/sito-progettoaral`; un push su `main` fa partire il deploy.
Dockerfile come gli altri siti Jekyll: build con Ruby, servito da nginx con `nginx.conf`.
La build installa `tzdata`: senza, Jekyll ignora `timezone: Europe/Rome` e gli articoli scritti fra
mezzanotte e le 2 finiscono all'indirizzo del giorno prima.

Il WordPress (`wp-progettoaral-app` e `mariadb-progettoaral`) è fermo ma non cancellato, sul dominio
`vecchio-progettoaral.sintab.it`; copia finale in `hbox:dismessi/progettoaral-2026-12-19/`.
