<?php
/**
 * Plugin Name:       TSV Website
 * Description:       Ergänzungen für die Website des TSV 1911 Hochmössingen e. V. Erster Teil: Stil „Diashow“ für den Galerie-Block.
 * Version:           0.1.0
 * Requires at least: 6.6
 * Requires PHP:      8.1
 * Author:            TSV 1911 Hochmössingen e. V.
 * License:           GPL-2.0-or-later
 * License URI:       https://www.gnu.org/licenses/gpl-2.0.html
 * Text Domain:       tsv-website
 *
 * @package TSV\Website
 */

namespace TSV\Website;

defined( 'ABSPATH' ) || exit;

define( 'TSV_WEBSITE_VERSION', '0.1.0' );
define( 'TSV_WEBSITE_DATEI', __FILE__ );

require_once __DIR__ . '/includes/class-diashow.php';

Diashow::starten();
