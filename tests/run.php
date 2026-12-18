<?php
/**
 * Tests der reinen Logik ohne WordPress: php tests/run.php
 *
 * @package TSV\Website
 */

define( 'ABSPATH', __DIR__ . '/' );
require __DIR__ . '/../includes/class-diashow.php';

use TSV\Website\Diashow;

$bestanden = 0;
$fehler    = 0;

function pruefe( string $name, bool $ok ): void {
	global $bestanden, $fehler;
	if ( $ok ) {
		++$bestanden;
	} else {
		++$fehler;
		echo "FEHLER: $name\n";
	}
}

// Klasse des Blockstils erkennen
pruefe( 'Stil allein', Diashow::ist_diashow( array( 'className' => 'is-style-tsv-diashow' ) ) );
pruefe( 'Stil mit weiteren Klassen', Diashow::ist_diashow( array( 'className' => 'meine-klasse is-style-tsv-diashow  andere' ) ) );
pruefe( 'Leerzeichen am Rand', Diashow::ist_diashow( array( 'className' => '  is-style-tsv-diashow ' ) ) );
pruefe( 'ohne className', ! Diashow::ist_diashow( array() ) );
pruefe( 'leere className', ! Diashow::ist_diashow( array( 'className' => '' ) ) );
pruefe( 'anderer Stil', ! Diashow::ist_diashow( array( 'className' => 'is-style-default' ) ) );
pruefe( 'nur Teil des Namens', ! Diashow::ist_diashow( array( 'className' => 'is-style-tsv-diashow-alt' ) ) );
pruefe( 'Präfix davor', ! Diashow::ist_diashow( array( 'className' => 'x-is-style-tsv-diashow' ) ) );
pruefe( 'kein Text', ! Diashow::ist_diashow( array( 'className' => array( 'is-style-tsv-diashow' ) ) ) );
pruefe( 'Konstanten', 'is-style-' . Diashow::STIL === Diashow::KLASSE );

echo "$bestanden Tests bestanden" . ( $fehler ? ", $fehler fehlgeschlagen" : '' ) . "\n";
exit( $fehler ? 1 : 0 );
