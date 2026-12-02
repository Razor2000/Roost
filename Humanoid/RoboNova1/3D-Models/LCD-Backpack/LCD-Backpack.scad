// LCD backpack for the RoboNova-1: a removable case for a 16x2 serial LCD on the robot's back.
//
// Two printed parts:
//   tray  - sits on the robot's back plate; the LCD screws onto its four standoffs, screen out
//   bezel - the frame with the window, held by the same four screws (M2.5 x 16)
// Three ways to fix it (fixing, below):
//   "clips"  - a third part, the plate, screws to the back cover once; the case hooks onto it at
//              the top (two tongues under the plate's keepers) and snaps on at the bottom (two
//              hooks over ledges on the case). Pull the hooks' tabs out to take it off: no tools.
//   "screws" - four lugs on the case screw straight to the back cover.
//   "strap"  - neither: a hook-and-loop strap through the two slots, round the torso (under the
//              arms), and/or reclosable fastener pads (3M Dual Lock) in the base's recesses.
// The plate and the lugs use the same four screw points: the back cover's own two bottom screws
// (PH/M 2.6 into the back frame, manual p.49), lengthened, and two new ones near its top.
// MEASURE where the cover's bottom screws are (screw_dx, screw_bot) before printing.
// Take it off for floor routines: lying on the back or rolling would land on it
// (Addons/LCD-Display/addon.json: the lcd-backpack add-on blocks back and roll moves).
//
// MEASURE YOUR LCD FIRST (calipers): the defaults are SparkFun's 16x2 serial LCD (SerLCD
// v2.5, 80 x 36 mm board, M2.5 holes 75 x 31 mm apart) and the block model's back plate
// (95 mm wide, 54 mm tall: 3D-Models/RoboNova-Block-Model/RoboNova.scad). Print in PETG or
// PLA, 0.2 mm layers, the tray base down, the bezel face down; no supports.
//
// Customizer: part = "both" (laid out to print), "tray", "bezel", "plate", or "assembly" (on a
// ghost of the robot's back plate, to check the fit).

part = "assembly";   // ["assembly", "both", "tray", "bezel", "plate"]
fixing = "clips";    // ["clips", "screws", "strap"]

/* [The LCD (measure yours)] */
pcb_w      = 80;     // board width
pcb_h      = 36;     // board height
hole_dx    = 75;     // mounting holes, centre to centre, across
hole_dy    = 31;     // and up
hole_d     = 2.7;    // M2.5 clearance
bezel_w    = 71.5;   // the LCD's metal bezel, which sticks out through the window
bezel_h    = 24.5;
bezel_t    = 7.5;    // how far the bezel stands off the board's front
view_w     = 66;     // the window: a little bigger than the visible area (64.5 x 14)
view_h     = 17;
back_depth = 11;     // behind the board: the serial "backpack" board, header and lead

/* [The robot's back plate] */
plate_w    = 95;     // chest width (block model)
plate_h    = 54;     // chest plate height (block model: z 63 to 117 mm)

/* [Case] */
wall       = 1.8;
clear      = 0.6;    // round the board
r          = 3;      // corner radius
strap_w    = 22;     // hook-and-loop strap width (20 mm strap)
strap_t    = 3;
pad_d      = 0.8;    // reclosable fastener pad recess depth
$fn        = 40;

/* [Fixing to the back cover (measure the cover)] */
screw_dx   = 60;     // the cover's two bottom screws, centre to centre, across (MEASURE)
screw_bot  = 4;      // their height above the cover's bottom edge (MEASURE)
screw_top  = 4;      // the two new top screws, below the cover's top edge
screw_d    = 2.9;    // clearance for M2.6 (the cover's PH/M 2.6; PH/T 2.6 into the cover at the top)
plate_t    = 2.0;    // the clip plate
tongue_w   = 12;     // the case's top tongues, which slide under the plate's keepers
tongue_l   = 3.5;
tongue_dx  = 44;     // centre to centre, clear of the screws
hook_w     = 8;      // the plate's bottom snap hooks
hook_t     = 1.6;    // beam thickness: it flexes outward to let the ledge past
ledge_z    = 6;      // the catch on the case's bottom wall, above its base
ledge_d    = 1.2;    // how far the ledge (and the hook's barb) stick out
gap        = 0.3;    // sliding clearance

out_w  = pcb_w + 2 * (clear + wall);
out_h  = pcb_h + 2 * (clear + wall);
margin = (plate_h - out_h) / 2;          // the back cover showing above and below the case
// the four screw points in the case's coordinates (x across, y up, origin at its bottom-left)
screw_pts = [for (sx = [-1, 1], yy = [-margin + screw_bot, out_h + margin - screw_top])
             [out_w / 2 + sx * screw_dx / 2, yy]];
tray_t = wall + back_depth;              // base + room behind the board
bez_t  = 2.0;                            // bezel plate thickness

module rbox(w, h, t, rr = r) {           // a rounded box, corner at the origin
    hull() for (x = [rr, w - rr], y = [rr, h - rr]) translate([x, y, 0]) cylinder(r = rr, h = t);
}

module holes(d, t, z = -1) {
    for (sx = [-1, 1], sy = [-1, 1])
        translate([out_w / 2 + sx * hole_dx / 2, out_h / 2 + sy * hole_dy / 2, z]) cylinder(d = d, h = t);
}

module tray() {
    difference() {
        union() {
            if (fixing == "screws")                             // four lugs to the cover's screw points
                for (p = screw_pts) hull() {
                    translate([p[0], p[1], 0]) cylinder(d = 7, h = wall);
                    translate([p[0] - 3.5, p[1] < 0 ? wall : out_h - wall - 7, 0]) cube([7, 7, wall]);
                }
            if (fixing == "clips") {
                for (sx = [-1, 1])                              // tongues at the top, in the base's plane
                    translate([out_w / 2 + sx * tongue_dx / 2 - tongue_w / 2, out_h - 1, 0])
                        cube([tongue_w, tongue_l + 1, wall]);
                for (sx = [-1, 1])                              // ledges on the bottom wall for the hooks:
                    translate([out_w / 2 + sx * tongue_dx / 2 - hook_w / 2, 0, ledge_z])
                        rotate([90, 0, 90]) linear_extrude(hook_w) // flat top, 45-degree underside
                            polygon([[0, 0], [-ledge_d, 0], [0, -ledge_d]]);
            }
            difference() {                                      // the walls and base
                rbox(out_w, out_h, tray_t);
                translate([wall, wall, wall]) rbox(out_w - 2 * wall, out_h - 2 * wall, tray_t, max(0.5, r - wall));
            }
            for (sx = [-1, 1], sy = [-1, 1])                    // standoffs up to the board's back
                translate([out_w / 2 + sx * hole_dx / 2, out_h / 2 + sy * hole_dy / 2, 0]) cylinder(d = 5.5, h = tray_t);
        }
        holes(2.2, tray_t + 2, wall);                           // M2.5 screws tap into these (or heat-set inserts: 3.2 mm)
        // the LCD lead (3-wire servo-type plug) out of the bottom, towards the controller's header
        translate([out_w / 2 - 6, -1, wall + 1]) cube([12, wall + 2, back_depth]);
        // strap slots through the base, across the width
        for (x = [wall + 6, out_w - wall - 6 - strap_t])
            translate([x, (out_h - strap_w) / 2, -1]) cube([strap_t, strap_w, wall + 2]);
        // reclosable fastener pad recesses on the outside of the base
        for (x = [8, out_w - 8 - 18]) translate([x, 4, -0.01]) cube([18, out_h - 8, pad_d]);
        // contrast trimmer access (SerLCD: on the backpack board, adjust with a small screwdriver)
        translate([out_w / 2 + 20, out_h / 2, -1]) cylinder(d = 4, h = wall + 2);
        if (fixing == "screws") for (p = screw_pts) translate([p[0], p[1], -1]) cylinder(d = screw_d, h = wall + 2);
    }
}

// The clip plate: screwed to the back cover once; the case hooks on and off it.
module plate() {
    difference() {
        translate([0, -margin + 1, 0]) rbox(out_w, plate_h - 2, plate_t);
        for (p = screw_pts) translate([p[0], p[1], -1]) {
            cylinder(d = screw_d, h = plate_t + 2);
            translate([0, 0, plate_t + 1 - 0.6]) cylinder(d = 5, h = 2);   // the heads sit in shallow pockets
        }
    }
    for (sx = [-1, 1]) {
        x0 = out_w / 2 + sx * tongue_dx / 2;
        // keepers at the top: a short bridge the tongue slides under
        translate([x0 - tongue_w / 2 - 3, out_h + gap, 0]) difference() {
            cube([tongue_w + 6, tongue_l + gap + 2, plate_t + wall + gap + 1.4]);
            translate([3 - gap, -1, plate_t - 0.01]) cube([tongue_w + 2 * gap, tongue_l + gap + 1, wall + gap]);
        }
        // snap hooks at the bottom: a beam up beside the case's bottom wall, its barb over the ledge
        translate([x0 - hook_w / 2, -gap - ledge_d - hook_t, 0]) {
            cube([hook_w, hook_t, plate_t + ledge_z + 2.5]);
            translate([0, hook_t, plate_t + ledge_z + gap])          // barb: flat underside catches, ramp on top
                rotate([90, 0, 90]) linear_extrude(hook_w)
                    polygon([[0, 0], [ledge_d + gap, 0], [0, 2.5]]);
            translate([0, -4, plate_t + ledge_z + 0.5]) cube([hook_w, 4 + 0.01, 2]);   // finger tab
        }
    }
}

module bezel() {
    difference() {
        rbox(out_w, out_h, bez_t + bezel_t);
        // room for the board's front face and the LCD's metal bezel
        translate([wall, wall, -1]) rbox(out_w - 2 * wall, out_h - 2 * wall, bezel_t + 1, max(0.5, r - wall));
        translate([(out_w - bezel_w) / 2 - 0.4, (out_h - bezel_h) / 2 - 0.4, -1]) cube([bezel_w + 0.8, bezel_h + 0.8, bezel_t + 1.2]);
        // the window, chamfered so the screen reads from an angle
        hull() {
            translate([(out_w - view_w) / 2, (out_h - view_h) / 2, bezel_t]) cube([view_w, view_h, 0.01]);
            translate([(out_w - view_w) / 2 - bez_t, (out_h - view_h) / 2 - bez_t, bezel_t + bez_t + 0.01]) cube([view_w + 2 * bez_t, view_h + 2 * bez_t, 0.01]);
        }
        holes(hole_d, bez_t + bezel_t + 2);
        holes(5, 1.6, bezel_t + bez_t - 1.5);                    // screw heads sit flush
    }
    // posts that clamp the board against the standoffs (between the board's front and the bezel)
    for (sx = [-1, 1], sy = [-1, 1])
        translate([out_w / 2 + sx * hole_dx / 2, out_h / 2 + sy * hole_dy / 2, 0])
            difference() { cylinder(d = 5.5, h = bezel_t); translate([0, 0, -1]) cylinder(d = hole_d, h = bezel_t + 2); }
}

module lcd_ghost() {                     // the LCD board, its bezel and backpack, to check the fit
    color("green", 0.8) translate([(out_w - pcb_w) / 2, (out_h - pcb_h) / 2, 0]) cube([pcb_w, pcb_h, 1.6]);
    color("silver", 0.8) translate([(out_w - bezel_w) / 2, (out_h - bezel_h) / 2, 1.6]) cube([bezel_w, bezel_h, bezel_t]);
    color("darkblue") translate([(out_w - 64.5) / 2, (out_h - 14) / 2, 1.6 + bezel_t]) cube([64.5, 14, 0.1]);
    color("darkgreen", 0.8) translate([(out_w - 40) / 2, (out_h - 25) / 2, -8]) cube([40, 25, 8]);
}

lift = fixing == "clips" ? plate_t : 0;   // the case sits on the plate
if (part == "tray") tray();
else if (part == "bezel") translate([0, 0, bez_t + bezel_t]) mirror([0, 0, 1]) bezel();
else if (part == "plate") plate();
else if (part == "both") {
    tray();
    translate([out_w + 8, 0, bez_t + bezel_t]) mirror([0, 0, 1]) bezel();
    if (fixing == "clips") translate([0, out_h + plate_h - out_h + 16, 0]) plate();
} else {                                  // assembly, on a ghost of the back plate
    color("dimgray", 0.5) translate([-(plate_w - out_w) / 2, -margin, -3]) cube([plate_w, plate_h, 3]);
    if (fixing == "clips") color("skyblue") plate();
    if (fixing != "strap") color("black") for (p = screw_pts)
        translate([p[0], p[1], fixing == "clips" ? plate_t - 0.6 : wall]) cylinder(d = 4.5, h = 1.4);
    translate([0, 0, lift]) {
        color("orange") tray();
        translate([0, 0, tray_t]) lcd_ghost();
        color("gold") translate([0, 0, tray_t + 1.6]) bezel();
    }
}
echo(str("LCD backpack (", fixing, "): ", out_w, " x ", out_h, " mm, ", lift + tray_t + 1.6 + bez_t + bezel_t,
         " mm deep off the back plate; back plate ", plate_w, " x ", plate_h, " mm"));
