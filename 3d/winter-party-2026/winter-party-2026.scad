// Badge conmemorativo Winter Party 2026 — Makespace Madrid
// Impresión FDM a dos colores: cuerpo de un color y detalles enrasados del otro.
// Dos versiones con la misma geometría: amarillo-negro y negro-amarillo.
//
// Orientación de impresión (ya aplicada en el modelo):
//   z = 0          → FRENTE (diseño Winter Party), boca abajo sobre la cama.
//   z = thickness  → DORSO (QR de reclamación), mirando hacia arriba.
// El frente se modela en espejo para que, al dar la vuelta a la pieza
// sobre el eje vertical, se lea bien. Arriba (+Y) es arriba en ambas caras.
//
// part = "body" | "details" | "all"   (exporta cada parte por separado)
// Datum: centro del disco, cara frontal en z = 0.
//
// Si cambias `diameter`, regenera el arte para ese tamaño:
//   python generate.py --diameter <mm>
// (engrosa los trazos finos para el tamaño real; escalarlo aquí no lo hace).

include <qr.scad>
use <front.scad>

part = "all";

// --- Dimensiones (mm) --------------------------------------------------------
diameter      = 41.25; // diámetro del disco: 14 por cama en la A1 mini (sin torre)
thickness     = 2.4;   // grosor total (12 capas a 0.2)
body_color    = "yellow"; // sólo para la vista previa; el 3MF asigna los colores
inlay_front   = 0.6;   // insertos del frente (3 capas a 0.2)
inlay_back    = 0.6;   // insertos del dorso (3 capas a 0.2)

// Dorso: toda la cara es del color del cuerpo (margen del QR) salvo los módulos
// del QR y un borde fino. El QR se hace lo más grande posible dejando
// `qr_corner_quiet` módulos de margen en las esquinas; en los lados sale mayor.
back_rim        = 1.0; // borde del dorso, del color de los detalles
qr_corner_quiet = 1;   // módulos de margen en las esquinas del QR

// Llavero (opcional): pestaña con agujero en la parte superior
with_loop     = true;
loop_d        = 8;     // diámetro exterior de la pestaña
hole_d        = 3.5;   // agujero para anilla/cordón
loop_overlap  = 1.5;   // cuánto se funde la pestaña con el disco

min_qr_module = 0.8;   // por debajo, la boquilla de 0.4 no lo resuelve fiable

eps = 0.01;
$fn = 128;

R         = diameter / 2;
R_back    = R - back_rim;
qr_module = R_back / ((qr_modules / 2 + qr_corner_quiet) * sqrt(2));
qr_size   = qr_modules * qr_module;
loop_cy   = R + loop_d / 2 - loop_overlap;

echo(str("Módulo QR = ", qr_module, " mm; QR de ", qr_size, " mm"));
echo(str("Margen claro en los lados = ",
         (R_back - qr_size / 2) / qr_module, " módulos"));
assert(qr_module >= min_qr_module,
       str("Módulo QR de ", qr_module, " mm: demasiado pequeño, sube diameter"));
assert(inlay_front + inlay_back <= thickness - 1.0, "Núcleo demasiado fino");
if (abs(art_diameter() - diameter) > 0.01)
    echo(str("AVISO: front.scad está generado para ", art_diameter(),
             " mm; ejecuta generate.py --diameter ", diameter));

// --- Perfiles 2D -------------------------------------------------------------
module outline2d() {
    circle(r = R);
    loop2d();
}

module hole2d() {
    if (with_loop) translate([0, loop_cy]) circle(d = hole_d);
}

// Detalles del frente (texto, copo, anillo, chispas): las zonas amarillas del
// arte original, vistas desde fuera (sin espejo).
// El aro exterior se prolonga hasta el borde del disco (en el arte original
// quedaba un reborde fino del otro color por fuera).
ring_fill_from = 0.95; // × R: por encima de los puntos del aro (≤ 0,934 R)

module front_details2d() {
    scale(diameter / art_diameter()) front_art();
    difference() { circle(r = R); circle(r = ring_fill_from * R); }
}

module qr_dark2d() {
    translate([-qr_size / 2, -qr_size / 2])
        for (q = qr_rects)
            translate([q[0] * qr_module - eps, q[1] * qr_module - eps])
                square([q[2] * qr_module + 2 * eps, qr_module + 2 * eps]);
}

module loop2d() {
    if (with_loop) hull() {
        translate([0, loop_cy]) circle(d = loop_d);
        translate([0, R - loop_d]) circle(d = loop_d);
    }
}

// Detalles del dorso: los módulos oscuros del QR y el borde (que no cruza la
// pestaña, para que ésta quede entera del color del cuerpo).
module back_details2d() {
    qr_dark2d();
    difference() {
        difference() { circle(r = R + 1); circle(r = R_back); }
        offset(delta = back_rim) loop2d();
    }
}

// --- Sólidos -----------------------------------------------------------------
// Cada cara: el fondo (lo mayoritario) es del color del cuerpo y los detalles
// van en el otro color como insertos enrasados. La geometría es la misma en
// las dos versiones; sólo cambia qué filamento lleva cada parte.
module plate2d() { difference() { outline2d(); hole2d(); } }

// El frente se espeja en X porque se imprime boca abajo (visto desde abajo).
module details_face2d(face) {
    intersection() {
        plate2d();
        if (face == "front")
            mirror([1, 0]) front_details2d();
        else back_details2d();
    }
}

// over > 0 sólo para restar del cuerpo (sobresale de las caras); 0 al exportar.
module details3d(over = 0) {
    translate([0, 0, -over])
        linear_extrude(inlay_front + over) details_face2d("front");
    translate([0, 0, thickness - inlay_back])
        linear_extrude(inlay_back + over) details_face2d("back");
}

module body3d() {
    difference() {
        linear_extrude(thickness) plate2d();
        details3d(over = eps);
    }
}

detail_color = body_color == "yellow" ? "black" : "yellow";
module paint(col) { color(col == "black" ? "#111" : "#f5c400") children(); }

if (part == "body")    paint(body_color) body3d();
if (part == "details") paint(detail_color) details3d();
if (part == "all") {
    paint(body_color) body3d();
    paint(detail_color) details3d();
}
