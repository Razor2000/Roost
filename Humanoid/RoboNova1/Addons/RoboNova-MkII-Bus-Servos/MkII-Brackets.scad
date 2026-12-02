// RoboNova Mk II: printed brackets for Feetech STS3215 serial bus servos
// A STARTING SET, not a finished robot. The STS3215's outside size (45.2 x 24.7 x 35 mm)
// is published; its horn hole circle, idler size and body screw positions are NOT confirmed
// here. Download Feetech's (or Waveshare's) STS3215 STEP file and correct the values in
// the "[STS3215 (check against the STEP file)]" section before printing anything.
//
// Brackets:
//   clamp   - holds a servo body; its flat back face bolts to the next part
//   ubrkt   - U-bracket on a servo's horn and idler; its web bolts to the next clamp
//   cross   - two U-bracket webs at 90 degrees: hip and ankle (pitch + roll in one place)
//   foot    - sole plate with a clamp seat for the ankle-roll servo
// Views:
//   joint   - one servo in a clamp + U-bracket + the next servo, showing how they chain
//   set     - all brackets laid out for printing

part_to_render = "joint"; // [joint, set, clamp, ubrkt, cross, foot]

/* [STS3215 (check against the STEP file)] */
sv_l       = 45.2;   // body length
sv_w       = 24.7;   // body width
sv_h       = 35;     // body height (shaft axis direction)
shaft_from_end = 11; // shaft centre from the near end of the body
horn_d     = 22;     // 25T output horn disc
horn_t     = 3;
horn_pcd   = 14;     // screw circle on the horn
horn_screw = 2.4;    // M2 / M2.5 clearance
idler_d    = 10;     // rear idler boss (the STS3215 is "dual axis")
idler_t    = 3;
idler_screw= 3.2;

/* [Print] */
wall     = 3;        // bracket thickness
gap      = 0.6;      // fit clearance round the servo
bolt     = 3.3;      // M3 clearance for bracket-to-bracket joints
bolt_dx  = 16;       // joint bolt pattern (square)
reach    = 30;       // U-bracket: shaft axis to web

$fn = 48;
eps = 0.01;

// ---------- servo (placeholder model) ----------
// Body centred on its shaft axis: shaft along +z, body running back along -x.
module sts3215() {
    color([0.12, 0.12, 0.14]) translate([-(sv_l - shaft_from_end), -sv_w / 2, -sv_h / 2]) cube([sv_l, sv_w, sv_h]);
    color([0.75, 0.75, 0.78]) translate([0, 0, sv_h / 2]) cylinder(d = horn_d, h = horn_t);
    color([0.4, 0.4, 0.42]) translate([0, 0, -sv_h / 2 - idler_t]) cylinder(d = idler_d, h = idler_t);
}

// ---------- helpers ----------
module bolt_square(h, z0 = -1) { for (a = [-1, 1], b = [-1, 1]) translate([a * bolt_dx / 2, b * bolt_dx / 2, z0]) cylinder(d = bolt, h = h + 2); }
module rr(x, y, h, r = 3) { hull() for (a = [-1, 1], b = [-1, 1]) translate([a * (x / 2 - r), b * (y / 2 - r), 0]) cylinder(r = r, h = h); }

// ---------- clamp: sleeve round the body, back face for joints ----------
// Same frame as sts3215(): the back face is at the body's far end (x = -(sv_l - shaft_from_end)).
module clamp() {
    L = sv_l - 12;                         // leaves the horn end and cable exit free
    x1 = -(sv_l - shaft_from_end) - wall;  // outside of the back face
    difference() {
        translate([x1, -sv_w / 2 - gap - wall, -sv_h / 2 - gap - wall])
            cube([L + wall, sv_w + 2 * (gap + wall), sv_h + 2 * (gap + wall)]);
        translate([x1 + wall, -sv_w / 2 - gap, -sv_h / 2 - gap]) cube([L + 1, sv_w + 2 * gap, sv_h + 2 * gap]);
        // windows in the side walls: lighter, and screw access to the body
        for (s = [-1, 1]) translate([x1 + wall + 4, s > 0 ? sv_w / 2 + gap - 1 : -sv_w / 2 - gap - wall - 1, -sv_h / 2 + 5])
            cube([L - 10, wall + 2, sv_h - 10]);
        // joint bolts through the back face
        translate([x1 - 1, 0, 0]) rotate([0, 90, 0]) bolt_square(wall);
        // cable exit
        translate([x1 - 1, -5, sv_h / 2 - 3]) cube([wall + 2, 10, 6]);
    }
}

// ---------- U-bracket: on the horn and the idler, web at x = reach ----------
module ubrkt() {
    zt = sv_h / 2 + horn_t;                // top arm sits on the horn
    zb = -sv_h / 2 - idler_t - wall;       // bottom arm under the idler
    difference() {
        union() {
            for (z = [zt, zb]) hull() {
                translate([0, 0, z]) cylinder(d = horn_d + 2, h = wall);
                translate([reach - wall, -(sv_w / 2 + 2), z]) cube([wall, sv_w + 4, wall]);
            }
            translate([reach - wall, -(sv_w / 2 + 2), zb]) cube([wall, sv_w + 4, zt + wall - zb]);
        }
        for (a = [0:90:270]) rotate(a) translate([horn_pcd / 2, 0, zt - 1]) cylinder(d = horn_screw, h = wall + 2);
        translate([0, 0, zt - 1]) cylinder(d = 5, h = wall + 2);
        translate([0, 0, zb - 1]) cylinder(d = idler_screw, h = wall + 2);
        translate([reach - wall - 1, 0, (zt + wall + zb) / 2]) rotate([0, 90, 0]) bolt_square(wall);
        // room for the servo body to swing past the web
        translate([reach - wall - 1, -6, (zt + wall + zb) / 2 - 3]) cube([wall + 2, 12, 6]);
    }
}

// ---------- cross: two webs at 90 degrees (hip / ankle) ----------
module cross() {
    s = bolt_dx + 10;
    difference() {
        union() {
            translate([-wall, -s / 2, -s / 2]) cube([wall, s, s]);                 // face A (x)
            translate([-s / 2 - wall, -s / 2, s / 2 - wall + eps]) cube([s, s, wall]); // face B (z)
            hull() { translate([-wall, -s / 2, s / 2 - wall]) cube([wall, s, wall]);   // gusset
                     translate([-wall - 8, -s / 2, s / 2 - wall]) cube([wall, s, wall]); }
        }
        translate([-wall - 1, 0, 0]) rotate([0, 90, 0]) bolt_square(wall);
        translate([-s / 2 - wall + s / 2, 0, s / 2 - wall]) bolt_square(wall, -1);
    }
}

// ---------- foot ----------
foot_l = 95; foot_w = 60;
module foot() {
    difference() {
        union() {
            rr(foot_l, foot_w, 4, 6);
            translate([0, 0, 4 - eps]) rr(sv_w + 10, sv_l - 6, 3, 3);        // seat for the clamp
        }
        translate([0, 0, 0]) bolt_square(10);
        for (a = [-1, 1], b = [-1, 1]) translate([a * (foot_l / 2 - 16), b * (foot_w / 2 - 14), -1])
            rr(18, 16, 6, 4);                                                 // lightening
    }
}

// ---------- views ----------
module joint_demo() {
    sts3215();
    color([0.95, 0.65, 0.15]) clamp();
    color([0.25, 0.7, 0.95]) ubrkt();
    // next servo, rotated so its axis is at right angles, its clamp bolted to the web
    translate([reach + (sv_l - shaft_from_end) + wall, 0, (sv_h / 2 + horn_t + wall - sv_h / 2 - idler_t - wall) / 2])
        rotate([90, 0, 0]) { sts3215(); color([0.95, 0.65, 0.15]) clamp(); }
}

if (part_to_render == "joint") joint_demo();
else if (part_to_render == "set") {
    color([0.95, 0.65, 0.15]) translate([0, 0, sv_h / 2 + gap + wall]) clamp();
    color([0.25, 0.7, 0.95]) translate([60, 0, sv_h / 2 + idler_t + wall]) ubrkt();
    color([0.6, 0.85, 0.4]) translate([130, 0, 13]) cross();
    color([0.9, 0.9, 0.92]) translate([40, 80, 0]) foot();
}
else if (part_to_render == "clamp") clamp();
else if (part_to_render == "ubrkt") ubrkt();
else if (part_to_render == "cross") cross();
else if (part_to_render == "foot") foot();
