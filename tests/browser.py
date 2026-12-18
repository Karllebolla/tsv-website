"""Browsertest der Diashow in einem lokalen WordPress (Headless-Chrome mit Playwright).

Aufruf:  python3 tests/browser.py http://localhost:8099/turnen/ [Ausgabeordner]
Voraussetzung: Seite mit einer Galerie im Stil „Diashow“ (6 Fotos, „Bei Klick vergrößern“).
Kein Teil des Plugins (export-ignore).
"""

import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = sys.argv[1]
AUSGABE = Path(sys.argv[2] if len(sys.argv) > 2 else 'tests/ausgabe')
AUSGABE.mkdir(parents=True, exist_ok=True)

# Teile des Zusätzlichen CSS der echten Seite, die Galerien betreffen, und der Vorschlag für die Diashow
ZUSAETZLICH = """
.wp-block-gallery.has-nested-images.is-cropped figure.wp-block-image img { aspect-ratio: 3 / 2; height: auto !important; }
.wp-block-gallery.wp-block-gallery.has-nested-images figure.wp-block-image { flex-grow: 0; }
.is-style-tsv-diashow {
  --tsv-diashow-hintergrund: #F4F3F1;
  --tsv-diashow-rundung: 10px;
  --tsv-diashow-text-farbe: #5B5C61;
  --tsv-diashow-text-groesse: 15px;
  --tsv-diashow-akzent: #D30029;
}
"""

ergebnisse = []


def pruefe(name, ok, info=''):
    ergebnisse.append((name, ok))
    print(('OK    ' if ok else 'FEHLER') + ' ' + name + (f'  ({info})' if info else ''))


def aktiv(seite):
    return seite.evaluate("""() => [...document.querySelectorAll('.tsv-diashow-folie')]
        .findIndex(f => f.classList.contains('tsv-diashow-folie--aktiv'))""")


def sichtbare(seite):
    return seite.evaluate("""() => [...document.querySelectorAll('.wp-block-gallery figure.wp-block-image')]
        .filter(f => getComputedStyle(f).visibility === 'visible' && getComputedStyle(f).opacity !== '0').length""")


def oeffnen(browser, **optionen):
    kontext = browser.new_context(**optionen)
    seite = kontext.new_page()
    fehler = []
    seite.on('pageerror', lambda e: fehler.append(str(e)))
    seite.on('console', lambda m: fehler.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    seite.on('response', lambda r: fehler.append(f'{r.status} {r.url}') if r.status >= 400 and not r.url.endswith('favicon.ico') else None)
    seite.goto(URL)
    seite.add_style_tag(content=ZUSAETZLICH)
    seite.wait_for_load_state('networkidle')
    return kontext, seite, fehler


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/google-chrome')

    # 1. Computer
    kontext, seite, fehler = oeffnen(browser, viewport={'width': 1280, 'height': 900})
    seite.mouse.move(5, 5)
    pruefe('Galerie wird zur Diashow', seite.evaluate("!!document.querySelector('.tsv-diashow--aktiv')"))
    pruefe('genau ein Foto sichtbar', sichtbare(seite) == 1, sichtbare(seite))
    pruefe('6 Punkte, Pfeile, Pause', seite.evaluate("""() => document.querySelectorAll('.tsv-diashow-punkt').length === 6
        && !!document.querySelector('.tsv-diashow-zurueck') && !!document.querySelector('.tsv-diashow-weiter')
        && document.querySelector('.tsv-diashow-pause').getAttribute('aria-label') === 'Diashow anhalten'"""))
    pruefe('Start bei Foto 1', aktiv(seite) == 0)
    pruefe('Punkt 1 aktiv', seite.evaluate("document.querySelectorAll('.tsv-diashow-punkt')[0].getAttribute('aria-current') === 'true'"))
    pruefe('versteckte Fotos inert', seite.evaluate("[...document.querySelectorAll('.tsv-diashow-folie')].filter(f => f.inert).length === 5"))
    galerie = seite.locator('.tsv-diashow--aktiv')
    seite.evaluate("document.querySelector('.tsv-diashow--aktiv').scrollIntoView({block: 'center'})")
    seite.mouse.move(5, 5)
    box = galerie.bounding_box()
    pruefe('Höhe = 4:3-Foto + Unterschrift + Steuerung', box['width'] * 0.75 + 60 < box['height'] < box['width'] * 0.75 + 140,
           f"{round(box['width'])} x {round(box['height'])}")
    hoehe_vorher = box['height']
    seite.screenshot(path=str(AUSGABE / 'pc.png'), clip={'x': box['x'] - 20, 'y': box['y'] - 20, 'width': box['width'] + 40, 'height': box['height'] + 40})
    time.sleep(5.8)
    pruefe('wechselt nach 5 s von selbst', aktiv(seite) == 1, aktiv(seite))
    pruefe('Höhe bleibt beim Wechsel', abs(galerie.bounding_box()['height'] - hoehe_vorher) < 2)

    # Maus darüber hält an
    seite.mouse.move(box['x'] + box['width'] / 2, box['y'] + 100)
    stand = aktiv(seite)
    time.sleep(5.8)
    pruefe('Maus über der Diashow hält an', aktiv(seite) == stand)
    seite.mouse.move(5, 5)
    time.sleep(5.8)
    pruefe('nach dem Wegfahren geht es weiter', aktiv(seite) == (stand + 1) % 6, aktiv(seite))

    # Pfeile und Punkte
    stand = aktiv(seite)
    seite.click('.tsv-diashow-weiter')
    pruefe('Pfeil weiter', aktiv(seite) == (stand + 1) % 6)
    seite.click('.tsv-diashow-zurueck')
    seite.click('.tsv-diashow-zurueck')
    pruefe('Pfeil zurück', aktiv(seite) == (stand + 5) % 6)
    seite.click('.tsv-diashow-punkt >> nth=5')
    pruefe('Punkt 6', aktiv(seite) == 5)
    pruefe('Ansage für Screenreader', 'Foto 6 von 6' in seite.inner_text('.tsv-diashow-ansage'), seite.inner_text('.tsv-diashow-ansage'))
    seite.click('.tsv-diashow-weiter')
    pruefe('nach dem letzten wieder das erste', aktiv(seite) == 0)

    # Pause
    seite.click('.tsv-diashow-pause')
    pruefe('Pause-Knopf zeigt „starten“', seite.get_attribute('.tsv-diashow-pause', 'aria-label') == 'Diashow starten')
    seite.mouse.move(5, 5)
    time.sleep(5.8)
    pruefe('angehalten bleibt stehen', aktiv(seite) == 0)
    seite.click('.tsv-diashow-pause')
    seite.mouse.move(5, 5)
    time.sleep(5.8)
    pruefe('wieder gestartet', aktiv(seite) == 1, aktiv(seite))

    # Lightbox
    stand = aktiv(seite)
    bild = seite.locator('.tsv-diashow-folie--aktiv img')
    src = bild.get_attribute('src')
    bild.click()
    seite.wait_for_timeout(800)
    offen = seite.evaluate("!!document.querySelector('.wp-lightbox-overlay.active')")
    pruefe('Klick öffnet die Lightbox', offen)
    gross = seite.evaluate("(document.querySelector('.wp-lightbox-overlay.active .lightbox-image-container img[src]') || {}).src || ''")
    pruefe('Lightbox zeigt das angeklickte Foto', src.split('/')[-1].split('-')[0] in gross, gross.split('/')[-1])
    seite.screenshot(path=str(AUSGABE / 'pc-lightbox.png'))
    seite.mouse.move(5, 5)
    time.sleep(5.8)
    pruefe('Diashow hält bei offener Lightbox', aktiv(seite) == stand)
    seite.click('.wp-lightbox-overlay.active .wp-lightbox-close-button')
    seite.wait_for_timeout(800)
    pruefe('Lightbox geschlossen', not seite.evaluate("!!document.querySelector('.wp-lightbox-overlay.active')"))
    seite.mouse.move(5, 5)
    time.sleep(5.8)
    pruefe('nach dem Schließen geht es weiter', aktiv(seite) == (stand + 1) % 6, aktiv(seite))

    # Tastatur
    seite.click('body', position={'x': 5, 'y': 5})
    seite.focus('.tsv-diashow-weiter')
    seite.keyboard.press('Shift+Tab')
    seite.keyboard.press('Tab')
    stand = aktiv(seite)
    seite.keyboard.press('ArrowRight')
    pruefe('Pfeiltaste rechts', aktiv(seite) == (stand + 1) % 6)
    stand = aktiv(seite)
    time.sleep(5.8)
    pruefe('Tastaturfokus hält an', aktiv(seite) == stand)
    pruefe('keine Fehler in der Konsole (Computer)', not fehler, '; '.join(fehler))
    kontext.close()

    # 2. Handy mit Wischen
    kontext, seite, fehler = oeffnen(browser, viewport={'width': 375, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=2)
    seite.evaluate("document.querySelector('.tsv-diashow--aktiv').scrollIntoView({block: 'center'})")
    box = seite.locator('.tsv-diashow--aktiv').bounding_box()
    seite.screenshot(path=str(AUSGABE / 'handy.png'), clip={'x': 0, 'y': max(0, box['y'] - 40), 'width': 375, 'height': min(812, box['height'] + 80)})
    pruefe('kein seitliches Scrollen', seite.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))

    def wischen(von, nach):
        seite.evaluate(f"""() => {{
            const img = document.querySelector('.tsv-diashow-folie--aktiv img');
            const r = img.getBoundingClientRect(); const y = r.top + r.height / 2;
            const opt = (x) => ({{bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: true, clientX: x, clientY: y}});
            img.dispatchEvent(new PointerEvent('pointerdown', opt(r.left + r.width * {von})));
            img.dispatchEvent(new PointerEvent('pointerup', opt(r.left + r.width * {nach})));
            img.dispatchEvent(new MouseEvent('click', {{bubbles: true, cancelable: true, clientX: r.left + r.width * {nach}, clientY: y}}));
        }}""")

    stand = aktiv(seite)
    wischen(0.8, 0.2)
    seite.wait_for_timeout(500)
    pruefe('nach links wischen = nächstes Foto', aktiv(seite) == (stand + 1) % 6)
    pruefe('Wischen öffnet keine Lightbox', not seite.evaluate("!!document.querySelector('.wp-lightbox-overlay.active')"))
    wischen(0.2, 0.8)
    seite.wait_for_timeout(500)
    pruefe('nach rechts wischen = voriges Foto', aktiv(seite) == stand)
    seite.tap('.tsv-diashow-folie--aktiv img')
    seite.wait_for_timeout(800)
    pruefe('Antippen öffnet die Lightbox', seite.evaluate("!!document.querySelector('.wp-lightbox-overlay.active')"))
    seite.screenshot(path=str(AUSGABE / 'handy-lightbox.png'))
    pruefe('keine Fehler in der Konsole (Handy)', not fehler, '; '.join(fehler))
    kontext.close()

    # 3. Bewegung reduzieren
    kontext, seite, fehler = oeffnen(browser, viewport={'width': 1280, 'height': 900}, reduced_motion='reduce')
    seite.mouse.move(5, 5)
    pruefe('reduzierte Bewegung: startet angehalten', seite.get_attribute('.tsv-diashow-pause', 'aria-label') == 'Diashow starten')
    time.sleep(5.8)
    pruefe('reduzierte Bewegung: kein Wechsel', aktiv(seite) == 0)
    seite.click('.tsv-diashow-weiter')
    pruefe('reduzierte Bewegung: Pfeile gehen', aktiv(seite) == 1)
    kontext.close()

    # 4. Ohne JavaScript: normale Galerie
    kontext = browser.new_context(viewport={'width': 1280, 'height': 900}, java_script_enabled=False)
    seite = kontext.new_page()
    seite.goto(URL)
    pruefe('ohne JavaScript normale Galerie', seite.locator('.wp-block-gallery figure.wp-block-image').count() == 6
           and seite.locator('.tsv-diashow-steuerung').count() == 0 and seite.locator('.tsv-diashow--aktiv').count() == 0)
    kontext.close()
    browser.close()

fehlgeschlagen = [n for n, ok in ergebnisse if not ok]
print(f'{len(ergebnisse) - len(fehlgeschlagen)} von {len(ergebnisse)} bestanden')
sys.exit(1 if fehlgeschlagen else 0)
