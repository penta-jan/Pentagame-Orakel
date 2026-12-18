// Pentagame-Orakel-W20
// Ein Ikosaeder, dessen 30 Kanten in den fünf Farben der Elemente eingefärbt sind.
// Jede Fläche hat drei verschiedene Kantenfarben; jede Ecke berührt alle fünf.
// Liest man die drei Kanten der oberen Fläche im Uhrzeigersinn, beginnend mit der Kante,
// die einem am nächsten liegt, erhält man eines der 60 Tripel des Pentagame-Orakels,
// und jedes Tripel kommt genau einmal vor (20 Flächen x 3 Anfangskanten).
//
// teil = "vorschau"  : farbige Vorschau aller Teile
// teil = "koerper"   : der Würfelkörper (mit Rillen an den Kanten, auch einfarbig druckbar und dann bemalbar)
// teil = 0 ... 4     : die Kantenleisten einer Farbe (für Mehrfarbdruck, passgenau in die Rillen)
//
// Lizenz und Idee: Pentagame-Orakel, https://github.com/penta-jan/Pentagame-Orakel

teil      = "vorschau";
kante     = 14;    // Kantenlänge in mm (14 mm ergibt etwa 21 mm von Fläche zu Fläche)
leiste    = 1.2;   // Breite der Farbleiste auf jeder Fläche (= Radius des Kantenzylinders) in mm
eckabstand= 2.6;   // Leisten enden so weit vor den Ecken, in mm (mindestens etwa 2 x leiste)
rundung   = 0.94;  // Ecken abrunden: Schnitt mit einer Kugel vom Bruchteil des Umkugelradius (1 = scharf)
$fn       = 48;

// Farben der Elemente; Farbklasse 0 ... 4 -> Element (frei wählbar, jede Zuordnung ergibt alle 60 Tripel)
farben = ["#2e9e3e", "#d62828", "#f2c80f", "#f4f4f4", "#1f6fd1"]; // Holz, Feuer, Erde, Metall, Wasser

R = kante / 1.0514622;   // Umkugelradius des Ikosaeders zur Kantenlänge
ri = kante * 0.7557613;  // Inkugelradius: der Würfel steht auf einer Fläche, Unterseite bei z = 0

punkte = [
  [0.602224, 0.076493, -0.794655],
  [-0.234867, -0.559787, -0.794655],
  [-0.367356, 0.483295, -0.794655],
  [-0.380024, -0.905755, 0.187593],
  [-0.594395, 0.781987, 0.187593],
  [0.974418, 0.123767, 0.187593],
  [0.380024, 0.905755, -0.187593],
  [0.594395, -0.781987, -0.187593],
  [-0.974418, -0.123767, -0.187593],
  [-0.602224, -0.076493, 0.794655],
  [0.234867, 0.559787, 0.794655],
  [0.367356, -0.483295, 0.794655]
];
flaechen = [[0,1,2], [0,7,1], [0,2,6], [0,6,5], [0,5,7], [1,8,2], [1,7,3], [1,3,8], [2,4,6], [2,8,4], [3,7,11], [3,9,8], [3,11,9], [4,10,6], [4,8,9], [4,9,10], [5,6,10], [5,11,7], [5,10,11], [9,11,10]];
// [Ecke a, Ecke b, Farbklasse]
kanten = [
  [0, 1, 0],
  [0, 2, 1],
  [0, 5, 2],
  [0, 6, 3],
  [0, 7, 4],
  [1, 2, 2],
  [1, 3, 1],
  [1, 7, 3],
  [1, 8, 4],
  [2, 4, 0],
  [2, 6, 4],
  [2, 8, 3],
  [3, 7, 2],
  [3, 8, 0],
  [3, 9, 3],
  [3, 11, 4],
  [4, 6, 2],
  [4, 8, 1],
  [4, 9, 4],
  [4, 10, 3],
  [5, 6, 0],
  [5, 7, 1],
  [5, 10, 4],
  [5, 11, 3],
  [6, 10, 1],
  [7, 11, 0],
  [8, 9, 2],
  [9, 10, 0],
  [9, 11, 1],
  [10, 11, 2]
];

module ikosaeder() {
  intersection() {
    scale(R) polyhedron(points=punkte, faces=flaechen);
    sphere(r = R * rundung, $fn = 96);
  }
}

module kantenzylinder(k) {
  a = punkte[k[0]] * R; b = punkte[k[1]] * R;
  v = b - a; l = norm(v); u = v / l;
  // Zylinder entlang der Kante, an beiden Enden um eckabstand gekürzt
  translate(a + u * eckabstand)
    rotate([0, acos(u[2]), atan2(u[1], u[0])])
      cylinder(r = leiste, h = l - 2 * eckabstand);
}

module leisten(farbe) {
  intersection() {
    ikosaeder();
    union() for (k = kanten) if (k[2] == farbe) kantenzylinder(k);
  }
}

module koerper() {
  difference() {
    ikosaeder();
    for (k = kanten) kantenzylinder(k);
  }
}

translate([0, 0, ri])
if (teil == "vorschau") {
  color("#8a8a8a") koerper();
  for (i = [0:4]) color(farben[i]) leisten(i);
} else if (teil == "koerper") {
  koerper();
} else {
  leisten(teil);
}
