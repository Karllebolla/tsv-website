/**
 * TSV Website – Diashow für den Galerie-Block (Stil „Diashow“).
 *
 * Macht aus einer Galerie mit der Klasse is-style-tsv-diashow eine Diashow:
 * immer ein Foto, Wechsel alle 5 Sekunden, Pfeile, Punkte, Pause-Knopf,
 * Wischen am Handy, Pfeiltasten. Ein Klick auf das Foto öffnet wie gewohnt
 * die WordPress-Lightbox („Bei Klick vergrößern“).
 *
 * Hält an: Pause-Knopf, Maus über der Diashow, Tastaturfokus darin,
 * Lightbox offen, Diashow nicht im Bild, Tab im Hintergrund.
 * Bei „Bewegung reduzieren“ startet sie angehalten.
 *
 * Einfaches JavaScript ohne Bibliotheken und ohne Build. Ohne JavaScript
 * bleibt es eine normale Galerie.
 */
( function () {
	'use strict';

	var STANDARD_INTERVALL = 5000;
	var KUERZESTES_INTERVALL = 2000;
	var WISCHEN_AB = 40; // Pixel waagrecht

	var bewegungReduziert = !! ( window.matchMedia && window.matchMedia( '(prefers-reduced-motion: reduce)' ).matches );

	var SYMBOL = {
		zurueck: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
		weiter: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
		pause: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="6.5" y="5" width="3.5" height="14" rx="1" fill="currentColor"/><rect x="14" y="5" width="3.5" height="14" rx="1" fill="currentColor"/></svg>',
		start: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5.5v13a.8.8 0 0 0 1.2.7l10.4-6.5a.8.8 0 0 0 0-1.4L9.2 4.8A.8.8 0 0 0 8 5.5z" fill="currentColor"/></svg>'
	};

	/** Wechselzeit aus der CSS-Variable --tsv-diashow-intervall (z. B. „6s“), sonst 5 Sekunden. */
	function intervall( element ) {
		var wert = window.getComputedStyle( element ).getPropertyValue( '--tsv-diashow-intervall' ).trim();
		var zahl = parseFloat( wert );
		if ( ! zahl ) {
			return STANDARD_INTERVALL;
		}
		if ( /[^m]s$/.test( wert ) ) {
			zahl *= 1000;
		}
		return Math.max( KUERZESTES_INTERVALL, zahl );
	}

	function knopf( klasse, symbol, beschriftung ) {
		var b = document.createElement( 'button' );
		b.type = 'button';
		b.className = klasse;
		b.innerHTML = symbol;
		b.setAttribute( 'aria-label', beschriftung );
		return b;
	}

	function textVon( element ) {
		return element ? element.textContent.replace( /\s+/g, ' ' ).trim() : '';
	}

	function tastaturFokus( element ) {
		try {
			return element.matches( ':focus-visible' );
		} catch ( e ) {
			return true;
		}
	}

	function einrichten( galerie ) {
		if ( galerie.hasAttribute( 'data-tsv-diashow' ) ) {
			return;
		}
		var folien = Array.prototype.filter.call( galerie.children, function ( kind ) {
			return kind.matches( 'figure.wp-block-image' );
		} );
		if ( folien.length < 2 ) {
			return;
		}
		galerie.setAttribute( 'data-tsv-diashow', '' );

		var anzahl = folien.length;
		var aktuell = 0;
		var timer = null;
		var dauer = intervall( galerie );
		var zustand = {
			angehalten: bewegungReduziert,
			maus: false,
			fokus: false,
			lightbox: false,
			ausserhalb: false,
			verborgen: document.hidden
		};

		// Rollen und Beschriftungen für Screenreader
		var titel = null;
		Array.prototype.forEach.call( galerie.children, function ( kind ) {
			if ( kind.matches( 'figcaption' ) ) {
				titel = kind;
			}
		} );
		galerie.classList.add( 'tsv-diashow--aktiv' );
		galerie.setAttribute( 'role', 'region' );
		galerie.setAttribute( 'aria-roledescription', 'Diashow' );
		galerie.setAttribute( 'aria-label', textVon( titel ) || 'Fotos' );
		folien.forEach( function ( folie, i ) {
			folie.classList.add( 'tsv-diashow-folie' );
			folie.setAttribute( 'role', 'group' );
			folie.setAttribute( 'aria-roledescription', 'Foto' );
			folie.setAttribute( 'aria-label', ( i + 1 ) + ' von ' + anzahl );
		} );

		// Steuerung: Pause, zurück, Punkte, weiter
		var steuerung = document.createElement( 'div' );
		steuerung.className = 'tsv-diashow-steuerung';
		var pause = knopf( 'tsv-diashow-pause', '', '' );
		var zurueck = knopf( 'tsv-diashow-zurueck', SYMBOL.zurueck, 'Vorheriges Foto' );
		var weiter = knopf( 'tsv-diashow-weiter', SYMBOL.weiter, 'Nächstes Foto' );
		var punkte = document.createElement( 'div' );
		punkte.className = 'tsv-diashow-punkte';
		var punktKnoepfe = folien.map( function ( folie, i ) {
			var punkt = knopf( 'tsv-diashow-punkt', '', 'Foto ' + ( i + 1 ) + ' von ' + anzahl );
			punkt.addEventListener( 'click', function () {
				zeigen( i, true );
			} );
			punkte.appendChild( punkt );
			return punkt;
		} );
		var ansage = document.createElement( 'div' );
		ansage.className = 'tsv-diashow-ansage';
		ansage.setAttribute( 'aria-live', 'polite' );
		ansage.setAttribute( 'aria-atomic', 'true' );
		steuerung.appendChild( pause );
		steuerung.appendChild( zurueck );
		steuerung.appendChild( punkte );
		steuerung.appendChild( weiter );
		steuerung.appendChild( ansage );
		galerie.insertBefore( steuerung, titel );

		function laeuft() {
			return ! ( zustand.angehalten || zustand.maus || zustand.fokus || zustand.lightbox || zustand.ausserhalb || zustand.verborgen );
		}

		function planen() {
			window.clearTimeout( timer );
			timer = null;
			if ( laeuft() ) {
				timer = window.setTimeout( function () {
					zeigen( aktuell + 1, false );
				}, dauer );
			}
		}

		function zeigen( index, durchNutzer ) {
			aktuell = ( index % anzahl + anzahl ) % anzahl;
			folien.forEach( function ( folie, i ) {
				var sichtbar = i === aktuell;
				folie.classList.toggle( 'tsv-diashow-folie--aktiv', sichtbar );
				if ( sichtbar ) {
					folie.removeAttribute( 'aria-hidden' );
				} else {
					folie.setAttribute( 'aria-hidden', 'true' );
				}
				folie.inert = ! sichtbar;
			} );
			punktKnoepfe.forEach( function ( punkt, i ) {
				if ( i === aktuell ) {
					punkt.setAttribute( 'aria-current', 'true' );
				} else {
					punkt.removeAttribute( 'aria-current' );
				}
			} );
			if ( durchNutzer ) {
				var text = textVon( folien[ aktuell ].querySelector( 'figcaption' ) );
				ansage.textContent = 'Foto ' + ( aktuell + 1 ) + ' von ' + anzahl + ( text ? ': ' + text : '' );
			}
			planen();
		}

		function pauseAnzeigen() {
			pause.innerHTML = zustand.angehalten ? SYMBOL.start : SYMBOL.pause;
			pause.setAttribute( 'aria-label', zustand.angehalten ? 'Diashow starten' : 'Diashow anhalten' );
			galerie.classList.toggle( 'tsv-diashow--angehalten', zustand.angehalten );
		}

		pause.addEventListener( 'click', function () {
			zustand.angehalten = ! zustand.angehalten;
			if ( ! zustand.angehalten ) {
				// Wer ausdrücklich startet, will den Wechsel sehen, auch mit Fokus auf dem Knopf.
				zustand.fokus = false;
				zustand.maus = false;
			}
			pauseAnzeigen();
			planen();
		} );
		zurueck.addEventListener( 'click', function () {
			zeigen( aktuell - 1, true );
		} );
		weiter.addEventListener( 'click', function () {
			zeigen( aktuell + 1, true );
		} );

		// Maus über der Diashow (nur echte Maus, nicht Finger)
		galerie.addEventListener( 'pointerenter', function ( e ) {
			if ( 'mouse' === e.pointerType ) {
				zustand.maus = true;
				planen();
			}
		} );
		galerie.addEventListener( 'pointerleave', function ( e ) {
			if ( 'mouse' === e.pointerType ) {
				zustand.maus = false;
				planen();
			}
		} );

		// Tastatur
		galerie.addEventListener( 'focusin', function ( e ) {
			zustand.fokus = tastaturFokus( e.target );
			planen();
		} );
		galerie.addEventListener( 'focusout', function ( e ) {
			if ( ! e.relatedTarget || ! galerie.contains( e.relatedTarget ) ) {
				zustand.fokus = false;
				planen();
			}
		} );
		galerie.addEventListener( 'keydown', function ( e ) {
			if ( 'ArrowLeft' === e.key ) {
				zeigen( aktuell - 1, true );
				e.preventDefault();
			} else if ( 'ArrowRight' === e.key ) {
				zeigen( aktuell + 1, true );
				e.preventDefault();
			}
		} );

		// Wischen am Handy
		var start = null;
		var gewischt = false;
		galerie.addEventListener( 'pointerdown', function ( e ) {
			if ( 'mouse' === e.pointerType || e.target.closest( '.tsv-diashow-steuerung' ) ) {
				start = null;
				return;
			}
			start = { x: e.clientX, y: e.clientY };
		} );
		galerie.addEventListener( 'pointerup', function ( e ) {
			if ( ! start ) {
				return;
			}
			var dx = e.clientX - start.x;
			var dy = e.clientY - start.y;
			start = null;
			if ( Math.abs( dx ) >= WISCHEN_AB && Math.abs( dx ) > Math.abs( dy ) ) {
				gewischt = true;
				window.setTimeout( function () {
					gewischt = false;
				}, 400 );
				zeigen( dx < 0 ? aktuell + 1 : aktuell - 1, true );
			}
		} );
		galerie.addEventListener( 'pointercancel', function () {
			start = null;
		} );

		// Klicks: nach dem Wischen keine Lightbox; bei offener Lightbox anhalten
		galerie.addEventListener( 'click', function ( e ) {
			if ( gewischt ) {
				gewischt = false;
				e.preventDefault();
				e.stopPropagation();
				return;
			}
			if ( e.target.closest( '.tsv-diashow-folie' ) ) {
				window.setTimeout( lightboxBeobachten, 60 );
			}
		}, true );

		function lightboxBeobachten() {
			var overlay = document.querySelector( '.wp-lightbox-overlay.active' );
			if ( ! overlay || ! window.MutationObserver ) {
				return;
			}
			zustand.lightbox = true;
			planen();
			var beobachter = new MutationObserver( function () {
				if ( ! overlay.classList.contains( 'active' ) ) {
					beobachter.disconnect();
					zustand.lightbox = false;
					planen();
				}
			} );
			beobachter.observe( overlay, { attributes: true, attributeFilter: [ 'class' ] } );
		}

		// Nur wechseln, wenn die Diashow zu sehen ist
		if ( 'IntersectionObserver' in window ) {
			new IntersectionObserver( function ( eintraege ) {
				zustand.ausserhalb = ! eintraege[ eintraege.length - 1 ].isIntersecting;
				planen();
			}, { threshold: 0.3 } ).observe( galerie );
		}
		document.addEventListener( 'visibilitychange', function () {
			zustand.verborgen = document.hidden;
			planen();
		} );

		pauseAnzeigen();
		zeigen( 0, false );
	}

	Array.prototype.forEach.call( document.querySelectorAll( '.wp-block-gallery.is-style-tsv-diashow' ), einrichten );
}() );
