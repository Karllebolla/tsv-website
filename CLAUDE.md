# tsv-website – Ergänzungen für tsv-hochmoessingen.de

WordPress-Plugin „TSV Website“ für den TSV 1911 Hochmössingen e. V. Hier kommt alles hinein, was die Website braucht und nichts mit Terminen zu tun hat (Termine: Plugin `tsv-termine`, eigenes Repo `Karllebolla/tsv-termine`). Die Repo-Wurzel ist der Plugin-Ordner, die ausgelieferte ZIP enthält den Ordner `tsv-website/`.

Angelegt am 18.12.2026 auf Wunsch des Nutzers als eigenes Plugin statt im Termin-Plugin: anderes Thema, kleine Updates (das Termin-Plugin ist wegen der Texterkennung 4,4 MB groß), unabhängig voneinander. Das fussball.de-Widget bleibt im Termin-Plugin (Blocknamen `tsv-termine/…` stehen auf den Seiten).

## Arbeitsweise (vom Nutzer festgelegt, verbindlich)

- Antworten auf Deutsch, kurz und Schritt für Schritt. Vor jedem Schritt erklären, erst nach Freigabe umsetzen. Bei Unklarheiten fragen statt raten.
- Commit, Push und ZIP macht Claude auf Wunsch des Nutzers. Am Server ändert nur der Nutzer etwas (Installation per ZIP im WordPress-Backend).
- Keine Passwörter, Tokens oder Zugangsdaten in Code, Repo oder Chat.
- Keine externen Bibliotheken, keine kostenpflichtigen Abhängigkeiten, keine Build-Werkzeuge. PHP und einfaches JavaScript ohne JSX.
- Kein eigenes Design im Plugin: Das Plugin bringt nur CSS für die Anordnung mit. Farben, Schriften, Rundungen kommen vom Theme und aus dem „Zusätzlichen CSS“ im Website-Editor (dafür CSS-Variablen anbieten).
- Ohne JavaScript muss alles benutzbar bleiben. Bewegung nur, wenn „Bewegung reduzieren“ nicht eingestellt ist.
- Projektnotizen und Einbau laufen im claude.ai-Projekt „TSV Homepage“ (`claude/designkonzept-stand.md`).

## Umgebung auf dem Server

WordPress 7.1.5 (de_DE), Theme Twenty Twenty-Five (Block-Theme, kein Child-Theme), PHP 8.5 unter Windows/IIS, MySQL 8, Tabellenpräfix `tsvn_`. Adresse https://neu.tsv-hochmoessingen.de (hinter einer Vorschau-Anmeldung).

Plugin-Kopf: `Requires at least: 6.6`, `Requires PHP: 8.1`, Text-Domain `tsv-website`. Namespace `TSV\Website`, Präfix `tsv_website_`. Jede PHP-Datei beginnt mit `defined( 'ABSPATH' ) || exit;` (außer `uninstall.php`). Das Plugin speichert keine Daten; `uninstall.php` löscht nichts.

## Teil 1: Diashow für den Galerie-Block (Version 0.1.0, 18.12.2026)

Anlass: Fotos der Turnabteilung (Leistungsturnen, 6 Gruppen) sollen auf der Seite Turnen automatisch durchwechseln, mit Beschreibung; Klick vergrößert das Foto.

- **Bedienung im Editor:** normaler Galerie-Block mit Fotos, Bildunterschriften und „Bei Klick vergrößern“; in der Seitenleiste unter **Stile** „Diashow“ wählen (Blockstil `tsv-diashow`, Klasse `is-style-tsv-diashow`). Im Editor sieht es aus wie eine normale Galerie.
- **Laden:** `Diashow::ausgabe()` (Filter `render_block_core/gallery`) lädt `assets/diashow.css` und `assets/diashow.js` (Handle `tsv-website-diashow`, defer, Fußbereich) nur auf Seiten mit einer solchen Galerie. Das HTML der Galerie wird nicht verändert.
- **Website (`assets/diashow.js`):** immer ein Foto, Wechsel alle 5 s mit Überblenden (0,6 s); Steuerung unter dem Foto: Pause/Start, ‹, Punkte je Foto, ›. Wischen am Handy (ab 40 px waagrecht, `touch-action: pan-y`), Pfeiltasten. Klick auf das Foto öffnet die WordPress-Lightbox (nach dem Wischen unterdrückt). Hält an: Pause-Knopf, Maus über der Diashow, Tastaturfokus (`:focus-visible`) darin, Lightbox offen (`.wp-lightbox-overlay.active`), weniger als 30 % im Bild, Tab im Hintergrund. Bei „Bewegung reduzieren“ startet sie angehalten, ohne Überblenden.
- **Barrierefreiheit:** Galerie `role="region"`, `aria-roledescription="Diashow"`; Fotos `role="group"` mit „n von m“, versteckte Fotos `aria-hidden` und `inert`; Punkte mit `aria-current`; Ansage (`aria-live="polite"`) nur bei Bedienung durch den Nutzer.
- **CSS (`assets/diashow.css`):** alles in `@media (scripting: enabled)`. Ohne JavaScript normale Galerie; mit JavaScript schon vor dem Skript nur das erste Foto und Platz für die Steuerung (kein Springen). Fotos übereinander im Grid, Rahmen 4:3, ganzes Foto (`object-fit: contain`), Bildunterschrift unter dem Foto statt darauf.
- **Einstellbar im Zusätzlichen CSS** an `.is-style-tsv-diashow`: `--tsv-diashow-format` (4 / 3), `--tsv-diashow-einpassen` (contain|cover), `--tsv-diashow-intervall` (z. B. 6s, mindestens 2s), `--tsv-diashow-hintergrund`, `--tsv-diashow-rundung`, `--tsv-diashow-text-farbe`, `--tsv-diashow-text-groesse`, `--tsv-diashow-akzent` (aktiver Punkt).
- Vorschlag für das Zusätzliche CSS der Seite:
  ```css
  /* ===== Diashow (Plugin TSV Website) ===== */
  .is-style-tsv-diashow {
    --tsv-diashow-hintergrund: #F4F3F1;
    --tsv-diashow-rundung: 10px;
    --tsv-diashow-text-farbe: #5B5C61;
    --tsv-diashow-text-groesse: 15px;
    --tsv-diashow-akzent: #D30029;
  }
  ```

## Prüfen und Ausliefern

- Syntax: `php -l` für alle PHP-Dateien, `node --check assets/*.js`.
- Reine Logik: `php tests/run.php` (ohne WordPress).
- Browser: `python3 tests/browser.py <Adresse der Testseite>` gegen ein lokales WordPress (SQLite-Integration, Twenty Twenty-Five, Seite mit Galerie im Stil „Diashow“, 6 Fotos mit „Bei Klick vergrößern“). Prüft Wechsel, Steuerung, Lightbox, Wischen, Tastatur, reduzierte Bewegung, ohne JavaScript. Stand 0.1.0: 37 von 37.
- ZIP nach dem Commit: `git archive --format=zip --prefix=tsv-website/ -o ../tsv-website-<version>.zip HEAD` (`tests/`, `docs/`, `CLAUDE.md` per `export-ignore` ausgeschlossen). Version im Plugin-Kopf und in `TSV_WEBSITE_VERSION` bei jeder Auslieferung erhöhen.

## Dateien

```
tsv-website.php            Plugin-Kopf, Konstanten, Laden
includes/class-diashow.php Blockstil, Laden der Dateien, ist_diashow() (reine Logik)
assets/diashow.css         nur Anordnung
assets/diashow.js          Diashow
uninstall.php              löscht nichts
tests/run.php              Logik-Tests
tests/browser.py           Browsertest (lokales WordPress, Playwright)
```
