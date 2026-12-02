// RoboNova-1 controller upgrade: printed carrier for an ESP32-S3 + 2x PCA9685 + BNO085
// in place of the MR-C3024, bolted to the SAME four 5 mm standoffs on the back body frame.
//
// Coordinates, as you look at the robot's back with the cover off:
//   x = to the right, y = up (towards the head), z = out of the back (towards the cover).
//   z = 0 is the top of the four existing "Support 3x5mm" standoffs; x = y = 0 is the
//   centre of the MR-C3024's four mounting holes.
//
// Where the numbers come from (see README.md, "What the manual says"):
//   - Manual p.39: the MR-C3024 is held by four PH/M 3x4 mm screws; parts list p.7: four
//     "Support 3*5mm" standoffs under it. Manual p.48: servo leads are pushed under the board.
//   - Board size and hole spacing: MEASURED FROM THE PINOUT DRAWING (manual p.42) using the
//     2.54 mm header pitch as the scale: about 61 x 50 mm, holes about 36 x 25 mm apart.
//     *** Check the hole spacing with calipers before printing (mrc_hole_dx / dy). ***
//   - Seen from behind, the power switch is lower-left of the board and the charging jack
//     lower-right (manual p.43, p.49); the back cover has openings there.
//
// Parts: "deck" (lower plate, on the standoffs, carries both PCA9685 boards) and "bridge"
// (upper plate on two fins, carries the XIAO ESP32-S3, BNO085, 5 V regulator and switch).
// Both print flat without supports: the deck bottom-down, the bridge TOP-DOWN (fins up).

part_to_render = "assembly"; // [assembly, exploded, deck, bridge, compare]
show_ghosts    = true;       // show the boards, plugs and standoffs as see-through shapes

/* [MR-C3024 mounting (measure and correct)] */
mrc_w        = 61;    // board width  (drawing: ~61)
mrc_h        = 50;    // board height (drawing: ~50)
mrc_hole_dx  = 36;    // hole centres, left to right (drawing: ~36)
mrc_hole_dy  = 25;    // hole centres, bottom to top (drawing: ~25)
support_d    = 5.5;   // existing hex standoffs (ghost only)
support_h    = 5;
m3_clear     = 3.4;

/* [Deck] */
deck_t       = 3;
deck_margin  = 1.5;   // around the PCA9685 boards
deck_r       = 3;     // corner radius
window_frame = 4;     // solid rim left round the windows under each board
m3_nut_af    = 5.6;   // nut trap under the deck for the bridge fin screws
m3_nut_h     = 2.6;

/* [PCA9685 boards (Adafruit #815 layout; check yours)] */
pca_l        = 62.5;
pca_w        = 25.4;
pca_hole_l   = 55.9;  // hole spacing along the board
pca_hole_w   = 19.05; // hole spacing across the board
pca_gap      = 10;    // space between the two boards (terminal-block wires, fins)
pca_boss_h   = 3;
pca_boss_d   = 5.5;
pca_pilot    = 2.2;   // M2.5 self-tapping screw pilot
pca_t        = 1.6;
header_band  = 7.6;   // servo header block, 3 rows of pins along the outer edge
header_len   = 50;
plug_h       = 20;    // header pins + servo plugs above the board

/* [Bridge] */
bridge_gap   = 11;    // clearance from the PCA9685 top to the bridge underside
bridge_t     = 2.5;
bridge_hw    = 20;    // half width: must stay inside the servo-plug rows
fin_w        = 6;
fin_len      = 7;

/* [Parts on the bridge] */
xiao_l       = 21;    // Seeed XIAO ESP32-S3
xiao_w       = 17.8;
xiao_x       = 10;    // right side, USB-C pointing down to the old charging-jack opening
xiao_usb_y   = -32;   // y of the USB-C end
usb_notch_w  = 12;
sw_cut       = [10, 15]; // mini rocker (KCD11-type) snap-in cut-out
sw_x         = -9.5;  // where the MR-C3024's power switch was
sw_y         = -20;
sw_depth     = 10;    // switch body below the bridge
bno_l        = 25.4;  // Adafruit BNO085 (#4754)
bno_w        = 17.8;
bno_holes    = [20.32, 12.7];
bno_y        = 14;
bno_stand    = 3;
reg_size     = [17.8, 12.7]; // 5 V buck regulator (Pololu D24V10F5 size)
reg_xy       = [-10, -3];
pass_xy      = [10, -3];     // cable pass-through
pass_size    = [12, 8];

$fn = 40;
eps = 0.01;

// ---------- derived ----------
deck_top    = mrc_h / 2;
pca_cy      = deck_top - deck_margin - pca_l / 2;
deck_bottom = pca_cy - pca_l / 2 - deck_margin;
deck_hw     = pca_gap / 2 + pca_w + 0.4;
function pca_cx(s) = s * (pca_gap / 2 + pca_w / 2);
pca_z0      = deck_t + pca_boss_h;            // PCA9685 underside
pca_z1      = pca_z0 + pca_t;                 // PCA9685 top
bridge_z0   = pca_z1 + bridge_gap;            // bridge underside
bridge_z1   = bridge_z0 + bridge_t;
fin_h       = bridge_z0 - deck_t;
fin_y       = [deck_top - deck_margin - fin_len / 2, deck_bottom + deck_margin + fin_len / 2];
mrc_holes   = [for (sx = [-1, 1], sy = [-1, 1]) [sx * mrc_hole_dx / 2, sy * mrc_hole_dy / 2]];
pca_holes   = [for (s = [-1, 1], a = [-1, 1], b = [-1, 1])
                   [pca_cx(s) + a * pca_hole_w / 2, pca_cy + b * pca_hole_l / 2]];

echo(str("Deck ", 2 * deck_hw, " x ", deck_top - deck_bottom, " mm (MR-C3024 ", mrc_w, " x ", mrc_h, ")"));
echo(str("Bridge top ", bridge_z1, " mm above the standoffs; servo plugs reach ", pca_z1 + plug_h, " mm"));
assert(bridge_hw + 1 < pca_gap / 2 + pca_w - header_band, "bridge would sit over the servo plugs");

// ---------- helpers ----------
module rounded_rect(x0, y0, x1, y1, r, h) {
    hull() for (x = [x0 + r, x1 - r], y = [y0 + r, y1 - r]) translate([x, y, 0]) cylinder(r = r, h = h);
}
module slot(c, size, h) { translate([c[0] - size[0] / 2, c[1] - size[1] / 2, -1]) cube([size[0], size[1], h + 2]); }

// ---------- deck ----------
module deck() {
    difference() {
        union() {
            difference() {
                rounded_rect(-deck_hw, deck_bottom, deck_hw, deck_top, deck_r, deck_t);
                // windows under each board: lighter, and room to push spare lead under (manual p.48)
                for (s = [-1, 1])
                    translate([0, 0, -1]) rounded_rect(
                        pca_cx(s) - pca_w / 2 + window_frame, pca_cy - pca_l / 2 + window_frame + 3,
                        pca_cx(s) + pca_w / 2 - window_frame, pca_cy + pca_l / 2 - window_frame - 3, 2, deck_t + 2);
            }
            // rings round the four MR-C3024 screw holes (tied across the windows by ribs)
            // and the eight PCA9685 bosses
            for (p = mrc_holes) translate(p) cylinder(d = 9, h = deck_t);
            for (s = [-1, 1], sy = [-1, 1])
                translate([pca_cx(s) - pca_w / 2, sy * mrc_hole_dy / 2 - 2.5, 0]) cube([pca_w, 5, deck_t]);
            for (p = pca_holes) translate(p) cylinder(d = pca_boss_d + 3, h = deck_t);
            for (p = pca_holes) translate(p) cylinder(d = pca_boss_d, h = deck_t + pca_boss_h);
            // spine between the boards, under the fins
            translate([-fin_w / 2 - 1, deck_bottom + deck_margin, 0])
                cube([fin_w + 2, deck_top - deck_bottom - 2 * deck_margin, deck_t]);
        }
        for (p = mrc_holes) translate(p) translate([0, 0, -1]) cylinder(d = m3_clear, h = deck_t + 2);
        for (p = pca_holes) translate(p) translate([0, 0, 1]) cylinder(d = pca_pilot, h = deck_t + pca_boss_h);
        // M3 through-holes and nut traps (from below) for the bridge fins
        for (y = fin_y) translate([0, y, 0]) {
            translate([0, 0, -1]) cylinder(d = m3_clear, h = deck_t + 2);
            translate([0, 0, -eps]) rotate(30) cylinder(d = m3_nut_af / cos(30), h = m3_nut_h, $fn = 6);
        }
        // labels on the spine, readable from behind
        translate([0, (pca_cy), deck_t - 0.6]) rotate(90) linear_extrude(1)
            text("0-11 | 12-23", size = 3.2, halign = "center", valign = "center");
    }
}

// ---------- bridge (modelled the right way up; print it top-down) ----------
module bridge() {
    difference() {
        union() {
            translate([0, 0, bridge_z0]) rounded_rect(-bridge_hw, deck_bottom, bridge_hw, deck_top, 3, bridge_t);
            for (y = fin_y) translate([-fin_w / 2, y - fin_len / 2, deck_t]) cube([fin_w, fin_len, fin_h + eps]);
        }
        // fin screws: M3 x 20 from the top, nut under the deck
        for (y = fin_y) translate([0, y, 0]) {
            cylinder(d = m3_clear, h = 50);
            translate([0, 0, bridge_z1 - 0.8]) cylinder(d = 6.4, h = 2);   // shallow head seat
        }
        // USB-C notch below the XIAO, opening to the bottom edge
        translate([xiao_x - usb_notch_w / 2, deck_bottom - 1, bridge_z0 - 1])
            cube([usb_notch_w, xiao_usb_y - deck_bottom + 1 + 2, bridge_t + 2]);
        // power switch cut-out
        translate([sw_x - sw_cut[0] / 2, sw_y - sw_cut[1] / 2, bridge_z0 - 1]) cube([sw_cut[0], sw_cut[1], bridge_t + 2]);
        // BNO085 holes (M2.5 from below into 3 mm standoffs)
        for (a = [-1, 1], b = [-1, 1]) translate([a * bno_holes[0] / 2, bno_y + b * bno_holes[1] / 2, bridge_z0 - 1])
            cylinder(d = 2.7, h = bridge_t + 2);
        // zip-tie slots on the XIAO's left; on its right the ties wrap round the bridge edge
        for (yy = [-0.3, 0.3]) translate([xiao_x - (xiao_w / 2 + 2.2), xiao_usb_y + xiao_l / 2 + yy * xiao_l, bridge_z0])
            slot([0, 0], [1.8, 3.6], bridge_t);
        // cable pass-through
        translate([pass_xy[0], pass_xy[1], bridge_z0]) hull()
            for (dx = [-1, 1]) translate([dx * (pass_size[0] - pass_size[1]) / 2, 0, -1]) cylinder(d = pass_size[1], h = bridge_t + 2);
        // edge labels on top: which side each servo board serves
        for (s = [-1, 1]) translate([s * (bridge_hw - 4), deck_top - 4, bridge_z1 - 0.6]) linear_extrude(1)
            text(s < 0 ? "0-11" : "12-23", size = 2.6, halign = s < 0 ? "left" : "right", valign = "center",
                 $fn = 16);
    }
}

// ---------- ghosts ----------
module pca9685(s) {
    ox = pca_cx(s) + s * pca_w / 2;            // outer edge
    color([0.15, 0.30, 0.75], 0.85) translate([pca_cx(s) - pca_w / 2, pca_cy - pca_l / 2, pca_z0]) cube([pca_w, pca_l, pca_t]);
    // servo headers + plugs along the outer edge
    color([0.12, 0.12, 0.12], 0.75) translate([s > 0 ? ox - header_band - 0.8 : ox + 0.8, pca_cy - header_len / 2, pca_z1])
        cube([header_band, header_len, plug_h]);
    // terminal block on the inner edge, chip in the middle
    color([0.1, 0.55, 0.3], 0.8) translate([pca_cx(s) - s * pca_w / 2 - (s > 0 ? 0 : 7.5), pca_cy - 5, pca_z1]) cube([7.5, 10, 10]);
    color([0.05, 0.05, 0.05], 0.8) translate([pca_cx(s) - 4, pca_cy + 8, pca_z1]) cube([8, 8, 1.2]);
}
module ghosts(up = 0) {
    for (p = mrc_holes) color([0.8, 0.8, 0.8], 0.6) translate([p[0], p[1], -support_h]) cylinder(d = support_d, h = support_h, $fn = 6);
    color([0.85, 0.65, 0.25], 0.35) translate([-mrc_w / 2 - 12, deck_bottom - 18, -support_h - 1.5])
        cube([mrc_w + 24, deck_top - deck_bottom + 30, 1.5]);           // back body frame (rough)
    for (s = [-1, 1]) pca9685(s);
    translate([0, 0, up]) bridge_ghosts();
}
module bridge_ghosts() {
    // XIAO ESP32-S3 with its USB-C end down
    color([0.2, 0.2, 0.25], 0.9) translate([xiao_x - xiao_w / 2, xiao_usb_y, bridge_z1]) cube([xiao_w, xiao_l, 1.2]);
    color([0.75, 0.75, 0.78], 0.9) translate([xiao_x - 6, xiao_usb_y + 6, bridge_z1 + 1.2]) cube([12, 12, 2.4]);
    color([0.7, 0.7, 0.72], 0.9) translate([xiao_x - 4.5, xiao_usb_y - 1, bridge_z1 + 1.2]) cube([9, 7.3, 3.2]);
    // BNO085 on standoffs
    color([0.45, 0.15, 0.55], 0.9) translate([-bno_l / 2, bno_y - bno_w / 2, bridge_z1 + bno_stand]) cube([bno_l, bno_w, 1.6]);
    for (a = [-1, 1], b = [-1, 1]) color("white", 0.8)
        translate([a * bno_holes[0] / 2, bno_y + b * bno_holes[1] / 2, bridge_z1]) cylinder(d = 4.5, h = bno_stand);
    // regulator
    color([0.1, 0.5, 0.2], 0.9) translate([reg_xy[0] - reg_size[0] / 2, reg_xy[1] - reg_size[1] / 2, bridge_z1]) cube([reg_size[0], reg_size[1], 4]);
    // rocker switch: face above, body below
    color([0.85, 0.1, 0.1], 0.95) translate([sw_x - sw_cut[0] / 2 - 1, sw_y - sw_cut[1] / 2 - 1, bridge_z1]) cube([sw_cut[0] + 2, sw_cut[1] + 2, 5]);
    color([0.15, 0.15, 0.15], 0.8) translate([sw_x - sw_cut[0] / 2 + 0.5, sw_y - sw_cut[1] / 2 + 0.5, bridge_z0 - sw_depth]) cube([sw_cut[0] - 1, sw_cut[1] - 1, sw_depth]);
}
assert(bridge_z0 - sw_depth > pca_z1 + 0.5, "switch body would hit the left PCA9685");
module mrc3024_ghost() {
    color([0.1, 0.55, 0.2], 0.45) difference() {
        translate([-mrc_w / 2, -mrc_h / 2, 0]) cube([mrc_w, mrc_h, 1.6]);
        for (p = mrc_holes) translate([p[0], p[1], -1]) cylinder(d = 3.2, h = 4);
    }
}

// ---------- output ----------
deck_col   = [0.92, 0.92, 0.95];
bridge_col = [0.25, 0.75, 0.95];

if (part_to_render == "deck") color(deck_col) deck();
else if (part_to_render == "bridge") color(bridge_col) translate([0, 0, bridge_z1]) mirror([0, 0, 1]) bridge(); // print orientation
else if (part_to_render == "compare") {
    color(deck_col) deck();
    translate([0, 0, deck_t + 0.2]) mrc3024_ghost();
} else if (part_to_render == "exploded") {
    color(deck_col) deck();
    color(bridge_col) translate([0, 0, 25]) bridge();
    if (show_ghosts) ghosts(25);
} else {
    color(deck_col) deck();
    color(bridge_col) bridge();
    if (show_ghosts) ghosts();
}
