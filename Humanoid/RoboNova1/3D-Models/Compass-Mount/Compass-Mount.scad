// Compass mount for the RoboNova-1: a printed bridge that holds the Devantech CMPS14 compass
// behind the head, away from the servos' motor magnets (proposal 0058,
// Proposals/0058-compass-mount.md).
//
// The bridge stands on the back cover's top, on its two corners, held by the cover's own two
// PH/T 2 x 26 mm screws (manual p.49), which go through the bridge's feet, then the cover, into
// the frame, as before. A counterbore in each foot lets the stock screws still reach (about
// 1.2 mm less thread in the frame). Two legs rise inboard of the screws, so a screwdriver
// reaches them from above, and a beam joins them above the head's top, so the head turns
// freely underneath. The seat sits on the beam's middle, between the two shoulder servos and
// above the head-pan servo: as far from the servos as the back allows. It's fixed to the body,
// so the heading needs no pan correction.
//
// The seat: the CMPS14 (18.5 x 24.5 mm, two holes on a diagonal, from its datasheet's board
// drawing) on two standoffs, screwed down with M2 screws, low walls on three sides and open at
// the front, where its six pins stand up for the lead's plugs. The board's pin edge is its
// forward arrow's end, so the open side faces the robot's front.
//
// MEASURE FIRST: the robot's sizes below are ESTIMATES (the screws' spacing from the manual's
// photo, the head from the block model). See README.md, "Before printing: measure". Print in
// PETG or PLA, 0.2 mm layers, standing on its feet, no supports: 45-degree corbels shorten the
// beam's bridge to about 38 mm, and a 45-degree flare carries the seat out over the beam.

part = "assembly";   // ["assembly", "bridge"]

/* [The robot (measure yours)] */
screw_sp = 78;     // the back cover's two top screws, centre to centre (ESTIMATE from p.49's photo)
head_up  = 30;     // the head's top above the cover's top at the screws (ESTIMATE)
clear    = 8;      // the gap between the head's top and the beam's underside: the corbels
                   // hang this low near the legs, so keep clear >= corbel - (leg_x - leg_w/2 - head reach)
screw_d  = 2.4;    // clear hole for the stock PH/T 2 mm screw
head_d   = 4.6;    // counterbore for its pan head
under_t  = 1.2;    // what's left under the screw head: the stock screws lose this much thread

/* [The CMPS14 (from its datasheet)] */
b_w      = 18.5;   // board width (across the pins' row)
b_l      = 24.5;   // board length (pin edge to back)
b_t      = 1.6;    // board thickness
// The two holes, in the robot's frame: x from the board's right edge, y from its back edge
hole_a   = [3.5, 3.5];
hole_b   = [15, 17.5];
pilot_d  = 1.8;    // pilot hole for an M2 screw cut into the plastic (2.2 for a clear hole and a nut)

/* [The bridge] */
foot_w   = 11;     // each foot, side to side
foot_d   = 10;     // each foot, front to back
foot_t   = 3.5;
leg_w    = 6;      // the legs and the beam: this wide (side to side for a leg) ...
leg_d    = 7;      // ... and this deep (front to back)
beam_t   = 5;      // the beam's height
leg_in   = 7;      // each leg stands this far inboard of its screw
corbel   = 10;     // the 45-degree corbels under the beam's ends: longer is a shorter bridge, but lower

/* [Seat] */
fit      = 0.3;    // clearance round the board
wall     = 1.6;
floor_t  = 1.6;
stand_h  = 3;      // standoffs: room for the solder joints under the board
stand_d  = 5;
lip_up   = 1.0;    // how far the walls stand above the board's top face

/* [The drawing only (assembly)] */
head_w   = 35;     // the head block (the block model's)
screw_y  = -22;    // the screws' line behind the head's turning axis (ESTIMATE)

r   = 1.5;
$fn = 32;

in_w   = b_w + 2 * fit;
in_l   = b_l + 2 * fit;
seat_w = in_w + 2 * wall;
seat_l = in_l + 2 * wall;
seat_h = floor_t + stand_h + b_t + lip_up;
beam_z = head_up + clear;                 // the beam's underside, above the feet's undersides
leg_x  = screw_sp / 2 - leg_in;           // each leg's middle, from the bridge's middle
flare  = (seat_l - leg_d) / 2;            // the seat overhangs the beam by this, front and back
seat_z = beam_z + max(beam_t, flare);     // the seat floor's underside: high enough for a 45-degree flare
span   = 2 * (leg_x - leg_w / 2 - corbel); // what the beam bridges, between the corbels' tips

module rbox(w, l, t, rr = r) {            // centred in x and y, from z = 0 up
    hull() for (x = [-w / 2 + rr, w / 2 - rr], y = [-l / 2 + rr, l / 2 - rr]) translate([x, y, 0]) cylinder(r = rr, h = t);
}

// a hole position in the seat's frame (the seat's centre at 0, the robot's front at +y)
function hole_xy(h) = [in_w / 2 - fit - h[0], -in_l / 2 + fit + h[1]];

module seat() {                           // floor's underside at z = 0, the front (pins) at +y
    difference() {
        rbox(seat_w, seat_l, seat_h);
        translate([0, 0, floor_t]) rbox(in_w, in_l, seat_h, 0.5);                  // the pocket
        translate([-in_w / 2, seat_l / 2 - wall - 0.5, floor_t + stand_h]) cube([in_w, wall + 1, seat_h]);   // open front
    }
    for (h = [hole_a, hole_b]) translate(hole_xy(h)) difference() {
        cylinder(d = stand_d, h = floor_t + stand_h);
        translate([0, 0, 0.8]) cylinder(d = pilot_d, h = floor_t + stand_h);       // blind: 0.8 mm closed
    }
}

module bridge() {                         // the feet's undersides at z = 0, the screws at x = +-screw_sp/2
    for (s = [-1, 1]) {
        difference() {                    // a foot, reaching out from the leg to its screw
            hull() {
                translate([s * screw_sp / 2, 0, 0]) cylinder(d = foot_d, h = foot_t);
                translate([s * leg_x, 0, 0]) rbox(leg_w, foot_d, foot_t);
            }
            translate([s * screw_sp / 2, 0, -0.01]) cylinder(d = screw_d, h = foot_t + 0.02);
            translate([s * screw_sp / 2, 0, under_t]) cylinder(d = head_d, h = foot_t);
        }
        translate([s * leg_x, 0, foot_t - 0.01]) rbox(leg_w, leg_d, beam_z + beam_t - foot_t + 0.01, 1);   // a leg
        hull() {                          // a 45-degree corbel under each end of the beam: a shorter bridge
            translate([s * leg_x, 0, beam_z - corbel]) rbox(leg_w, leg_d, 0.01, 1);
            translate([s * (leg_x - leg_w / 2 - corbel + 0.25), 0, beam_z]) rbox(0.5, leg_d, 0.01, 0.2);
            translate([s * leg_x, 0, beam_z]) rbox(leg_w, leg_d, 0.01, 1);
        }
    }
    translate([0, 0, beam_z]) rbox(2 * leg_x + leg_w, leg_d, beam_t, 1);               // the beam
    hull() {                              // under the seat: from the beam's depth out to the seat's, at 45 degrees
        translate([0, 0, beam_z]) rbox(seat_w, leg_d, 0.01, 1);
        translate([0, 0, seat_z - 0.01]) rbox(seat_w, seat_l, 0.02);
    }
    translate([0, 0, seat_z - 0.01]) seat();
}

module board_ghost() {                    // in the seat's frame
    color("darkgreen") translate([-b_w / 2, -b_l / 2, floor_t + stand_h]) cube([b_w, b_l, b_t]);
    color("black") translate([-b_w / 2 + 2.5, b_l / 2 - 2.5, floor_t + stand_h + b_t]) cube([b_w - 5, 2.5, 2.5]);
    color("gold") for (i = [0:5]) translate([-b_w / 2 + 3.7 + i * 2.54, b_l / 2 - 1.25, floor_t + stand_h]) cylinder(d = 0.64, h = 11, $fn = 8);
}

module robot_ghost() {                    // the cover's top at the screws at z = 0, the head's axis at x = y = 0
    color([0.25, 0.25, 0.25, 0.5]) for (s = [-1, 1]) translate([s * screw_sp / 2 - 9, screw_y - 14, -6]) cube([18, 20, 6]);
    color([0.85, 0.7, 0.3, 0.6]) translate([-head_w / 2, -head_w / 2, head_up - 32]) cube([head_w, head_w, 32]);
    color([0.6, 0.6, 0.6, 0.6]) for (s = [-1, 1]) translate([s * screw_sp / 2, screw_y, under_t]) cylinder(d = 3.8, h = 1.5);
}

if (part == "bridge") bridge();
else {                                    // assembly: the bridge on the cover, behind the head
    robot_ghost();
    translate([0, screw_y, 0]) {
        color("orange") bridge();
        translate([0, 0, seat_z]) board_ghost();
    }
}
echo(str("Compass mount: ", screw_sp + foot_d, " mm wide; the beam ", beam_z, " mm above the feet, bridging ", span, " mm; the board ",
         seat_z + floor_t + stand_h, " mm above them"));
