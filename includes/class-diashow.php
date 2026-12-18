<?php
/**
 * Diashow für den Galerie-Block.
 *
 * Meldet für core/gallery den Blockstil „Diashow“ an (Klasse is-style-tsv-diashow).
 * Skript und CSS werden nur auf Seiten geladen, die eine solche Galerie enthalten.
 * Ohne JavaScript bleibt es eine normale Galerie.
 *
 * @package TSV\Website
 */

namespace TSV\Website;

defined( 'ABSPATH' ) || exit;

/**
 * Blockstil „Diashow“ und Laden der Dateien.
 */
final class Diashow {

	/** Name des Blockstils, ergibt die Klasse is-style-tsv-diashow. */
	public const STIL = 'tsv-diashow';

	/** CSS-Klasse, die WordPress für den Blockstil setzt. */
	public const KLASSE = 'is-style-tsv-diashow';

	/** Handle für Skript und CSS. */
	public const HANDLE = 'tsv-website-diashow';

	/**
	 * Hooks anmelden.
	 */
	public static function starten(): void {
		add_action( 'init', array( self::class, 'registrieren' ) );
		add_filter( 'render_block_core/gallery', array( self::class, 'ausgabe' ), 10, 2 );
	}

	/**
	 * Blockstil, Skript und CSS anmelden.
	 */
	public static function registrieren(): void {
		register_block_style(
			'core/gallery',
			array(
				'name'  => self::STIL,
				'label' => __( 'Diashow', 'tsv-website' ),
			)
		);

		$url = plugins_url( 'assets/', TSV_WEBSITE_DATEI );
		wp_register_style( self::HANDLE, $url . 'diashow.css', array(), TSV_WEBSITE_VERSION );
		wp_register_script(
			self::HANDLE,
			$url . 'diashow.js',
			array(),
			TSV_WEBSITE_VERSION,
			array(
				'in_footer' => true,
				'strategy'  => 'defer',
			)
		);
	}

	/**
	 * Lädt Skript und CSS, wenn eine Galerie den Stil „Diashow“ hat. Das HTML bleibt unverändert.
	 *
	 * @param string $html  Ausgabe des Blocks.
	 * @param array  $block Geparster Block.
	 */
	public static function ausgabe( string $html, array $block ): string {
		if ( self::ist_diashow( $block['attrs'] ?? array() ) ) {
			wp_enqueue_style( self::HANDLE );
			wp_enqueue_script( self::HANDLE );
		}
		return $html;
	}

	/**
	 * Hat die Galerie den Stil „Diashow“? (reine Logik, ohne WordPress)
	 *
	 * @param array $attrs Attribute des Galerie-Blocks.
	 */
	public static function ist_diashow( array $attrs ): bool {
		$klassen = $attrs['className'] ?? '';
		if ( ! is_string( $klassen ) || '' === $klassen ) {
			return false;
		}
		return in_array( self::KLASSE, preg_split( '/\s+/', trim( $klassen ) ), true );
	}
}
