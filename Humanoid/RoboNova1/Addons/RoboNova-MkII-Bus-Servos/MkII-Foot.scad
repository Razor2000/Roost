// RoboNova Mk II: sensing foot with four force sensors (FSRs) and a soft sole
//
// Stack, top to bottom:
//   top plate  - the ankle-roll servo's clamp bolts on (same 16 mm M3 square as the other
//                Mk II brackets); four shallow pockets underneath hold the FSRs; the ADS1115
//                board sits on top at the toe
//   sole plate - four small pucks press up on the FSRs' active areas, so ALL the robot's
//                weight on this foot passes through the four sensors
//   tread      - printed in TPU (95A): grips, and lets the foot settle on small bumps
//
// Coordinates: x = forward (toe at +x), y = left, z = up. One foot is modelled; print it
// twice (it's symmetric left/right).
//
// FSR size defaults are for Interlink FSR 402 (18.3 mm disc, 12.7 mm active area). Many
// cheaper thin-film sensors are similar; measure yours and adjust.

part_to_render = "exploded"; // [exploded, assembled, top, sole, tread, section]

/* [Foot] */
foot_l   = 95;
foot_w   = 60;
corner_r = 8;
top_t    = 4;
sole_t   = 3;
tread_t  = 2.5;

/* [Force sensors] */
fsr_x       = 32;     // sensor centres at (+-fsr_x, +-fsr_y)
fsr_y       = 17;
fsr_d       = 18.6;   // FSR disc (+ clearance)
fsr_active  = 12.7;
fsr_thick   = 0.45;
pocket_deep = 0.6;    // in the top plate's underside
tail_w      = 7.5;    // channel for the sensor's tail, out to the side edge
puck_d      = 10;     // smaller than the active area, so the force lands inside it
puck_h      = 1.2;

/* [Joining] */
bolt_dx    = 16;      // ankle clamp bolt square (matches MkII-Brackets.scad)
bolt       = 3.3;
float_pts  = [[40, 0], [-40, 0], [0, 26], [0, -26]];  // sole retaining screws
float_hole = 4.2;     // loose in the top plate: the sole must float on the pucks
pilot      = 2.6;     // M3 self-tapping into the sole plate

/* [ADS1115 board on the toe] */
ads_size = [17.8, 28.7];
ads_x    = 33;

$fn = 48;
eps = 0.01;
gap = puck_h + fsr_thick - pocket_deep;   // air gap between the plates when loaded
echo(str("Plate gap under load: ", gap, " mm"));
fsr_pts = [for (a = [-1, 1], b = [-1, 1]) [a * fsr_x, b * fsr_y]];

module outline(h, inset = 0) {
    hull() for (a = [-1, 1], b = [-1, 1])
        translate([a * (foot_l / 2 - corner_r), b * (foot_w / 2 - corner_r), 0]) cylinder(r = corner_r - inset, h = h);
}

module top_plate() {
    difference() {
        union() {
            outline(top_t);
            translate([-17.4, -19.6, top_t - eps]) cube([34.8, 39.2, 2]);   // clamp seat
        }
        // ankle clamp bolts
        for (a = [-1, 1], b = [-1, 1]) translate([a * bolt_dx / 2, b * bolt_dx / 2, -1]) cylinder(d = bolt, h = top_t + 4);
        // FSR pockets and tail channels (out to the nearest side edge)
        for (p = fsr_pts) {
            translate([p[0], p[1], -eps]) cylinder(d = fsr_d, h = pocket_deep);
            translate([p[0] - tail_w / 2, p[1] > 0 ? p[1] : -foot_w, -eps]) cube([tail_w, foot_w, pocket_deep]);
        }
        // loose holes for the sole's retaining screws
        for (p = float_pts) translate([p[0], p[1], -1]) cylinder(d = float_hole, h = top_t + 4);
        // zip-tie slots for the ADS1115 board
        for (b = [-1, 1]) translate([ads_x - 1, b * (ads_size[1] / 2 + 2.5) - 1.8, -1]) cube([2, 3.6, top_t + 2]);
        // (no lightening holes: every FSR needs solid plate behind it)
        // label
        translate([ads_x, 0, top_t - 0.6]) rotate(90) linear_extrude(1) text("TOE", size = 3.5, halign = "center", valign = "center");
    }
}

module sole_plate() {
    difference() {
        union() {
            outline(sole_t);
            for (p = fsr_pts) translate([p[0], p[1], sole_t - eps]) cylinder(d = puck_d, h = puck_h);
        }
        for (p = float_pts) translate([p[0], p[1], 0.8]) cylinder(d = pilot, h = sole_t + 2);
    }
}

module tread() {
    difference() {
        outline(tread_t);
        // grip grooves, 1 mm deep, on the underside
        for (i = [-6:6]) translate([i * 7 - 0.75, -foot_w, -eps]) rotate([0, 0, 0]) cube([1.5, foot_w * 2, 1]);
    }
}

// ghosts
module fsr_ghosts() {
    for (p = fsr_pts) {
        color([0.95, 0.85, 0.1]) translate([p[0], p[1], 0]) cylinder(d = fsr_d - 0.4, h = fsr_thick);
        color([0.6, 0.45, 0.1]) translate([p[0], p[1], 0.01]) cylinder(d = fsr_active, h = fsr_thick);
        color([0.95, 0.85, 0.1]) translate([p[0] - 3.5, p[1] > 0 ? p[1] : -foot_w / 2 - 6, 0]) cube([7, foot_w / 2 - fsr_y + 6, fsr_thick]);
    }
}
module ads_ghost() { color([0.1, 0.35, 0.75]) translate([ads_x - ads_size[0] / 2, -ads_size[1] / 2, 0]) cube([ads_size[0], ads_size[1], 1.6]); }

top_col = [0.25, 0.7, 0.95]; sole_col = [0.92, 0.92, 0.95]; tread_col = [0.15, 0.15, 0.17];

module stack(spread) {
    z_tread = 0;
    z_sole  = tread_t + spread;
    z_fsr   = z_sole + sole_t + puck_h + spread;
    z_top   = z_sole + sole_t + gap + 2 * spread;
    color(tread_col) translate([0, 0, z_tread]) tread();
    color(sole_col) translate([0, 0, z_sole]) sole_plate();
    translate([0, 0, z_fsr]) fsr_ghosts();
    color(top_col) translate([0, 0, z_top]) top_plate();
    translate([0, 0, z_top + top_t]) ads_ghost();
}

if (part_to_render == "exploded") stack(12);
else if (part_to_render == "assembled") stack(0);
else if (part_to_render == "top") translate([0, 0, top_t + 2]) mirror([0, 0, 1]) top_plate();  // print upside down
else if (part_to_render == "sole") sole_plate();
else if (part_to_render == "tread") tread();
else if (part_to_render == "section") difference() { stack(0); translate([-60, 0, -1]) cube([120, 40, 30]); }
