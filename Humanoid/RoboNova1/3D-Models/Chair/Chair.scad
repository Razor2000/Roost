// RoboNova-1 throne, futuristic version
// Robot sits with thighs on the seat, shins hanging down, feet in slots on a
// lower footrest (dais), hands resting in pockets in the seat. Faceted, chamfered
// shapes with open cut-outs: a winged backrest with side ribs and angled windows,
// low side fins instead of armrests, and a seat block opened up underneath.
// (The earlier spiked "barbarian" version is gone; this file replaces it.)
//
// Coordinate convention: every part is built from the origin outward.
// Base: x = [0,total_w], y = [0,base_l] (back -> front), z = [0, top].
//
// Printing: base prints upright as modelled; every cut-out in it has 45-degree tops so it
// needs no supports. The backrest prints lying on its flat back face.

use <../RoboNova-Block-Model/RoboNova.scad>

/* [Render] */
// "base"/"backrest" = single part in print orientation, "both" = the two side by side (two bed loads), "assembly" = preview with robot
part_to_render = "assembly"; // ["base", "backrest", "both", "assembly", "dimensions"]
// "seated" = RoboNova-1 servo model (RoboNova.scad) sitting on the throne
robot_preview  = "seated"; // ["seated", "evolution_stl", "none"]

// Robot sizes (hips, thighs, legs, feet, arms, hands) come from RoboNova.scad.
// To fit your own robot, put ruler measurements in the rn_*() functions there,
// and the throne resizes itself.

// The throne is the robot's standard start position, with a Hitec grip on each hand: the
// dart launcher comes off the right hand (back to its grip) before it sits, so the seat has
// no slot for it. These set the robot model's hands for everything in this file.
$rn_left_hand  = "grip";
$rn_right_hand = "grip";

/* [Seated pose] */
// The robot leans back this far against the backrest, so with the servos off gravity
// holds it in the chair instead of tipping it forward. Thighs stay flat on the seat,
// shins and arms hang straight down; the hip opens to 90 + recline degrees.
recline = 10;            // [0:1:15]

/* [Head rest] */
// Two wings either side of the head hold the top of the robot's back away from
// the backrest, leaving a channel behind the head for the serial plug, which goes
// straight down into the top of the torso back, and for its cable to rise and exit
// through the serial slot.
head_rest       = true;
head_rest_depth = 15;    // [0:1:30]   how far the wings hold the upper back off the panel
head_rest_w     = 22;    // [10:1:40]  width of each wing
head_rest_gap   = 3;     // [0:0.5:10] clearance between the wings and the sides of the head

/* [Robot fit clearances] */
hip_clearance     = 2;   // [0:0.5:6]   per side, between hips and arm channels
knee_clearance    = 3;   // [0:0.5:10]  seat front to the back of the shins
heel_clearance    = 2;   // [0:0.5:10]  toe-kick recess behind the heels
arm_clearance     = 3;   // [0:0.5:10]  per side, around the hanging arms
hand_clearance    = 0;   // [0:0.5:5]   gap under the hands (0 = hands rest on the hand pockets)
seat_pan_depth    = 3;   // [1:0.5:10]

/* [Footrest / dais] */
footrest_height = 16;    // [8:1:40]   top of the footrest above the floor
dais_chamfer    = 4;     // [0:0.5:10] front top edge
dais_lift       = 4;     // [0:0.5:8]  45-degree undercut round the bottom: makes it look like it hovers
front_margin    = 8;     // [4:1:20]
foot_depth      = 6;     // [2:0.5:15] depth of the foot slots

/* [Side fins] */
// The arms hang straight down beside the hips and the hands sit in pockets in the seat,
// which hold them in place. These fins outside the arms are only for looks and to stop
// the arms being knocked; set side_fins = false to leave them off.
side_fins       = true;
fin_width       = 14;    // [8:1:30]   also the seat-block wall outside the hand pockets (14 keeps the throne inside the print bed; 13 breaks through to the pockets)
fin_height_back = 42;    // [10:1:100] above the seat, at the backrest
fin_height_front = 16;   // [6:1:60]   above the seat, at the front
fin_front_chamfer = 4;   // [0:0.5:10]
fin_windows     = true;  // diamond cut-outs through the fins

/* [Backrest] */
chair_wall_thick = 6;    // [3:0.5:12]
backrest_above_head = 22; // [0:1:60]  panel top (centre) above the robot's head (leaves room for the name)
rib_width        = 18;   // [8:1:30]   side ribs
rib_depth        = 8;    // [0:1:20]   ribs stand proud of the panel front
wing_rise        = 26;   // [0:1:60]   outer tips of the ribs above the panel top
wing_drop        = 7;    // [0:1:30]   rib tops slope down inward by this much
spine_w          = 72;   // [40:1:100] solid centre strip carrying the serial slot and power openings
groove_depth     = 25;   // [10:1:40]
groove_inset     = 3;    // [2:0.5:8]
fit_clearance    = 0.25; // [0:0.05:0.6] per side, groove and foot slots

/* [Name plates] */
// Engraved into the seat front and the back of the base (the back face of the base is
// vertical when printing, so the lettering prints cleanly with no supports).
name_text   = "RoboNova-1";
name_font   = "Agency FB:style=Bold";  // Windows/Office font; try "Bahnschrift" or "Liberation Sans:style=Bold"
name_size_front = 16;    // [6:1:30]  letter height (mm)
name_size_back  = 20;    // [6:1:40]
name_depth  = 1.2;       // [0.4:0.1:3]
name_spacing = 1.15;     // [0.8:0.05:1.6] letter spacing
// Third name on the backrest front, just above the seated robot's head, so it still
// shows when the robot is sitting (its shins cover the seat-front name). Scaled to fit
// the solid centre strip.
name_above_head = true;

/* [Light lines] */
// Shallow grooves for a "lit edge" look: paint them, or press in 2 mm LED strip/EL wire.
light_lines  = true;
line_w       = 1.6;      // [0.8:0.1:4]
line_depth   = 1.0;      // [0.4:0.1:2]

/* [Material saving] */
under_seat_tunnels = true; // open the seat block front-to-back and side-to-side underneath
tunnel_wall        = 6;    // [3:0.5:12] wall kept round the tunnels

/* [Rear access openings] */
// From the Hitec manual (p.42-43, 54): the serial cable's plug goes straight down into
// a jack at the top of the torso back, just beside the head; the red power switch is in
// the lower middle of the back cover; the charging jack is at the bottom of the board.
serial_slot_w      = 36;  // [20:1:60]  covers the jack being up to ~12 mm off centre
serial_slot_below  = 12;  // [0:1:30]   slot starts this far below the top of the torso
serial_slot_above  = 30;  // [15:1:60]  and reaches this far above it (room for the plug to bend back)
// Seen from behind, the red power switch is a little LEFT of centre and the black DC
// charging jack a little RIGHT, both at the bottom of the controller board (manual p.43
// back-view photo). Offsets are + to the right as seen from behind (= robot's right).
power_switch_dx    = -12; // [-30:1:30]
power_switch_w     = 34;  // [20:1:60]
// Heights are above the seated robot's hip axis, so the openings follow the robot when its
// sizes in RoboNova.scad change (the seat height depends on them).
power_window_lo    = 11.5; // [-20:0.5:60]  bottom of the switch window
power_window_hi    = 71.5; // [20:0.5:120]  above the power switch
power_jack_dx      = 12;  // [-30:1:30]
power_jack_w       = 30;  // [16:1:60]  room for the plug and its cable
power_jack_hi      = 63.5; // [20:0.5:120]  top of the cable slot (above the jack)
// The charging plug goes up into the jack vertically from below, so the cable slot runs
// right down through the backrest's bottom edge and tab, into a trough in the back of the
// seat. The trough's floor opens into the tunnel under the seat, so the cable can drop
// straight down and out under the throne (or lie in the trough and leave out the back).
power_cable_drop   = true;
power_trough_depth = 24;  // [8:1:40]   below the seat top
power_trough_reach = 12;  // [0:1:30]   how far the trough runs forward of the head-rest line

/* [Structure (material saving)] */
// Seat block: hollowed from below into rows of 45-degree pointed cells (prints without
// supports) under a thin deck, leaving an outer shell, the pocket walls and thin ribs.
seat_cells  = true;
cell_w      = 20;    // [10:1:40]  width of each cell
cell_rib    = 2.4;   // [1.2:0.2:5] ribs between cells (6 perimeters of a 0.4 mm nozzle)
shell       = 3;     // [2:0.2:6]  outer walls round the cells
deck_t      = 3;     // [2:0.2:6]  seat deck over the cells
dais_cells  = true;  // pointed channels under the footrest
// Backrest: an open truss (frame, side ribs, spine bars, zigzag struts) instead of a plate.
backrest_truss = true;
frame_w     = 7;     // [4:0.5:14]  outer frame and spine bars
strut_w     = 6;     // [3:0.5:12]  zigzag struts
truss_bays  = 4;     // [2:1:8]     zigzag segments per side
port_bezel  = 4;     // [2:0.5:8]   frame round the rear openings
bezel_lip   = 1.5;   // [0:0.5:4]   bezels stand this far proud of the front face
port_chamfer = 9;    // [0:1:20]    45-degree corners on the rear openings
// A shallow stepped edge round every opening, on the face you see. Steps are on top faces
// or have 45-degree tops, so they print without supports.
// Soft outer edges: rounds the outside edges of the footrest, seat, fins and backrest
// (the backrest's flat back, which sits on the print bed, stays square).
edge_round    = 2;   // [0:0.5:5]  radius (0 = sharp)
cutout_indent = true;
indent_band   = 1.5; // [0.5:0.1:4]  width of the step
indent_depth  = 1.0; // [0.4:0.1:3]  depth of the step

/* [Print bed] */
// Each part has to fit the printer (a Prusa: 250 x 210 x 220 mm) with a little room for the
// skirt. The base prints upright; the backrest lies on its back with its height along x.
bed_x      = 250;
bed_y      = 210;
bed_z      = 220;
bed_margin = 3;          // [0:0.5:10] kept clear at each edge

/* [Preview placement] */
model_display_offset = 120;
model_z_offset       = 200;
print_spacing        = 10;

/* [Hidden] */
$fn = 40;
eps = 0.01;
edge_chamfer = 4;         // corner radius of the dais and seat block, seen from above

// --- ROBOT-DRIVEN DIMENSIONS (from RoboNova.scad, seated pose with `recline`) ---
robot_hip_width = rn_hip_block_w();
stance_center_to_center = 2 * (rn_hip_x() + rn_foot_x_out());
foot_width      = rn_foot_w();
foot_length     = rn_foot_l();

// Vertical: sole rests on the bottom of the foot slot, thighs on the seat pan
sole_z      = footrest_height - foot_depth;
pan_z       = sole_z + rn_seated_sole();
seat_height = pan_z + seat_pan_depth;
hip_axis_z  = pan_z + rn_seat_drop();
// Rear power openings, above the seat top (backrest coordinates)
power_window_z0 = hip_axis_z - seat_height + power_window_lo;
power_window_z1 = hip_axis_z - seat_height + power_window_hi;
power_jack_z1   = hip_axis_z - seat_height + power_jack_hi;

// Arms hang straight down: a channel for each arm between the hips and the fin
arm_ch_x0   = rn_arm_x() - rn_arm_w() / 2 - arm_clearance;   // from the centre line
arm_ch_x1   = rn_arm_x() + rn_arm_w() / 2 + arm_clearance;
// Shoulder axis once the robot leans back; the arms hang vertically from it
shoulder_dy = -rn_shoulder_z() * sin(recline);       // behind the hip axis
shoulder_wz = hip_axis_z + rn_shoulder_z() * cos(recline);
hand_z      = shoulder_wz - rn_arm_drop() - hand_clearance;  // under the hands
arm_gap     = 2 * arm_ch_x1;                         // inner width between the fins
// Hand pockets below the seat: wider than the arm channel for the gripper hands
hand_x0     = rn_arm_x() - rn_hand_w() / 2 - arm_clearance;
hand_x1     = rn_arm_x() + rn_hand_w() / 2 + arm_clearance;

seat_w      = arm_gap + 2 * fin_width;               // seat block / backrest width

foot_slot_w = foot_width  + 2 * fit_clearance;
foot_slot_l = foot_length + 2 * fit_clearance;
stance_w    = stance_center_to_center + foot_slot_w;
total_w     = max(seat_w, stance_w + 2 * chair_wall_thick);
seat_x0     = (total_w - seat_w) / 2;

// Front to back
groove_y0   = groove_inset;
groove_y1   = groove_y0 + chair_wall_thick + 2 * fit_clearance;
backrest_front = groove_y0 + fit_clearance + chair_wall_thick;
head_rest_d = head_rest ? head_rest_depth : 0;
hip_axis_y  = backrest_front + head_rest_d + rn_back_reclined(recline);  // upper back on the head rest
hand_y      = hip_axis_y + shoulder_dy;              // hands hang under the shoulders
knee_y      = hip_axis_y + rn_thigh_len();
seat_y0     = groove_y1 + 1;
fin_y0      = groove_y1 + rib_depth + 0.5;           // clear of the backrest ribs
seat_front  = knee_y - rn_leg_back() - knee_clearance;   // shins hang here; the ankle servo sticks out behind them
foot_y0     = knee_y + rn_foot_fwd() - foot_length / 2 - fit_clearance;  // heel
toe_kick_d  = max(0, seat_front - foot_y0 + heel_clearance);            // recess for the heels
toe_kick_h  = rn_foot_t() - foot_depth + 2;
base_l      = foot_y0 + foot_slot_l + front_margin;

// Hand pocket box (y)
pocket_y0   = hand_y - rn_hand_d() / 2 - arm_clearance;
pocket_y1   = hand_y + rn_hand_d() / 2 + arm_clearance;

// Backrest panel (centre) reaches just above the seated robot's head
backrest_height = rn_seat_drop() + rn_chest_z1() + 2 + rn_head_h() + backrest_above_head;
backrest_top    = backrest_height + wing_rise;

// Under-seat tunnels: front-to-back under the middle, side-to-side under everything
tun_y0 = groove_y1 + tunnel_wall;
tun_y1 = seat_front - toe_kick_d - tunnel_wall;
tun_zt = min(hand_z, pan_z) - tunnel_wall;           // highest point of any tunnel
assert(rn_left_hand() == "grip" && rn_right_hand() == "grip",
       "the throne seats the robot with a grip on each hand (set at the top of this file)");

// Heel recess: half-width (over the foot slots) and the top of its 45-degree ceiling at the
// seat front; the seat-front light lines and name sit above it.
heel_hw     = stance_w / 2 + 2;
heel_top    = footrest_height + toe_kick_h + toe_kick_d;
front_lines_z0 = heel_top + 4;

assert(groove_depth < seat_height - chair_wall_thick, "groove_depth too deep");
assert(footrest_height >= foot_depth + 3, "footrest too thin for the foot slots");
assert(fin_y0 < seat_front - 20, "seat too shallow for the side fins");
assert(arm_ch_x0 >= robot_hip_width / 2 + hip_clearance, "arms overlap the hips: check rn_arm_x() in RoboNova.scad");
assert(hand_z > footrest_height + 10, "hands hang too low for the hand pockets");
// The pockets are below the seat top, so they only have to clear what the thighs rest on:
// the knee bracket's back plate (the horns ride rn_seat_drop() above the seat). Keep 2 mm.
thigh_rest_x = rn_hip_x() + rn_servo_h() / 2 + 1.5;
assert(hand_x0 >= thigh_rest_x + 2, "hand pockets run under the thighs: check rn_hand_w() in RoboNova.scad");
assert(hand_x1 < seat_w / 2 - 6, "hand pockets break through the side of the seat");

echo(str("Throne ", total_w, " x ", base_l, " mm, seat ", seat_height,
         " mm high, hands rest ", seat_height - hand_z, " mm below the seat top"));
// Top of the seated robot's torso, measured from the seat top (backrest z = 0)
torso_top_z  = hip_axis_z + rn_chest_z1() * cos(recline) - rn_chest_back() * sin(recline) - seat_height;
serial_z0    = torso_top_z - serial_slot_below;
serial_z1    = torso_top_z + serial_slot_above;
assert(serial_z1 < backrest_height - 8, "serial slot runs into the top of the backrest");

// Head-rest wings (backrest coordinates: x from the panel centre, z above the seat)
head_top_z   = hip_axis_z + (rn_chest_z1() + 2 + rn_head_h()) * cos(recline) - seat_height;
wing_x0      = max(rn_head_w() / 2 + head_rest_gap, serial_slot_w / 2);
wing_z0      = torso_top_z - 35;
wing_z1      = min(head_top_z + 5, backrest_height - 4);
assert(!head_rest || wing_x0 + head_rest_w < rn_chest_w() / 2 + 5,
       "head-rest wings miss the robot's back: reduce head_rest_gap or serial_slot_w");
assert(power_window_z1 < serial_z0 - 10, "power window and serial slot overlap: lower power_window_hi");
assert(spine_w / 2 >= max(abs(power_switch_dx) + power_switch_w / 2,
                          abs(power_jack_dx) + power_jack_w / 2, serial_slot_w / 2) + 6,
       "spine too narrow for the rear openings: widen spine_w");
// Power-cable trough: from the back of the seat to a little in front of the head-rest line,
// staying behind the robot's hip servos (they reach ~32 mm behind the hip axis)
trough_y1 = backrest_front + head_rest_d + power_trough_reach;
assert(!power_cable_drop || trough_y1 < hip_axis_y - 32, "power trough runs under the robot's hips: reduce power_trough_reach");
// Band for the name above the head (clear of the head, head-rest wings and serial slot)
head_name_z0 = max(head_top_z, head_rest ? wing_z1 : 0, serial_z1) + 3;
head_name_z1 = backrest_height - 3;
assert(!name_above_head || name_text == "" || head_name_z1 - head_name_z0 >= 12,
       "no room for the name above the head: raise backrest_above_head");
// Print sizes on the bed (x, y, z) and the check that each part fits
base_print_size     = [total_w, base_l, seat_height + max(side_fins ? fin_height_back : 0, 0)];
backrest_print_size = [backrest_top + groove_depth - 0.5, seat_w,
                       chair_wall_thick + max(rib_depth, head_rest ? head_rest_depth : 0, bezel_lip)];
function fits_bed(s) = s.x <= bed_x - 2 * bed_margin && s.y <= bed_y - 2 * bed_margin && s.z <= bed_z;
assert(fits_bed(base_print_size), str("base ", base_print_size, " does not fit the print bed"));
assert(fits_bed(backrest_print_size), str("backrest ", backrest_print_size, " does not fit the print bed"));
echo(str("Print: base ", base_print_size, ", backrest ", backrest_print_size, " (bed ", [bed_x, bed_y, bed_z], ")"));
echo(str("Serial slot ", serial_z0, "-", serial_z1, " mm above the seat; torso top at ", torso_top_z));

// --- HELPERS ---
// Box with 45-degree chamfered vertical edges.
module chamfer_box(size, c) {
    cc = min(c, size.x / 2 - eps, size.y / 2 - eps);
    if (cc <= 0) cube(size);
    else hull() {
        translate([cc, 0, 0]) cube([size.x - 2 * cc, size.y, size.z]);
        translate([0, cc, 0]) cube([size.x, size.y - 2 * cc, size.z]);
    }
}

// Same, with a 45-degree undercut round the bottom edge.
module lifted_box(size, c, lift) {
    if (lift <= 0) chamfer_box(size, c);
    else hull() {
        translate([lift, lift, 0]) chamfer_box([size.x - 2 * lift, size.y - 2 * lift, eps], c);
        translate([0, 0, lift]) chamfer_box([size.x, size.y, size.z - lift], c);
    }
}

// Prism from a convex 2D footprint (children), with a 45-degree undercut round the bottom
// and its top edge rounded with radius r.
module lifted_prism(h, lift, r = 0) {
    steps = 4;
    hull() {
        if (lift > 0) linear_extrude(eps) offset(delta = -lift) children();
        translate([0, 0, lift > 0 ? lift : 0]) linear_extrude(h - (lift > 0 ? lift : 0) - r) children();
        if (r > 0)
            for (i = [1 : steps]) {
                a = 90 * i / steps;
                translate([0, 0, h - r + r * sin(a) - eps]) linear_extrude(eps)
                    offset(delta = -(r - r * cos(a))) children();
            }
    }
}

// Round the convex corners of a 2D shape.
module round_corners_2d(rc) {
    if (rc > 0) offset(r = rc) offset(delta = -rc) children();
    else children();
}

// Cutter that rounds a horizontal edge running along +x: place it at the edge's start,
// with the edge where a +y face meets a +z face.
module round_edge_cutter_x(len, r)
    translate([0, -r, -r]) difference() {
        cube([len, r + 1, r + 1]);
        translate([-1, 0, 0]) rotate([0, 90, 0]) cylinder(r = r, h = len + 2, $fn = 24);
    }

// Side fin with all its edges rounded (convex profile, so minkowski stays quick).
module rounded_fin(x0) {
    r = edge_round;
    if (r <= 0) translate([x0, 0, seat_height - eps]) yz_extrude(fin_width) fin_profile();
    else translate([x0 + r, 0, seat_height - 3]) minkowski() {
        yz_extrude(fin_width - 2 * r) offset(delta = -r)
            polygon([[fin_y0, 0], [seat_front, 0], [seat_front, fin_height_front + 3],
                     [fin_y0, fin_height_back + 3]]);
        sphere(r = r, $fn = 12);
    }
}

// Extrude 2D children along +y from 0 to d, with the edges of the y = d face rounded by r
// (stacked inset layers; works for any 2D shape).
module front_rounded(d, r, steps = 4) {
    if (r <= 0) xz_extrude(d) children();
    else {
        xz_extrude(d - r + eps) children();
        for (i = [1 : steps]) {
            a0 = 90 * (i - 1) / steps;
            a  = 90 * i / steps;
            translate([0, d - r + r * sin(a0), 0])
                xz_extrude(r * (sin(a) - sin(a0)) + eps) offset(delta = -(r - r * cos(a))) children();
        }
    }
}

// Dais outline: full width under the seat, then angled in to just round the feet, with
// chamfered front corners.
dais_front_w = min(total_w, stance_w + 2 * chair_wall_thick + 4);
dais_corner  = 10;
module dais_footprint() {
    W  = total_w;
    d  = (W - dais_front_w) / 2;
    yS = seat_front - edge_chamfer;
    c  = dais_corner;
    polygon([[edge_chamfer, 0], [W - edge_chamfer, 0], [W, edge_chamfer], [W, yS],
             [W - d, yS + d], [W - d, base_l - c], [W - d - c, base_l],
             [d + c, base_l], [d, base_l - c], [d, yS + d],
             [0, yS], [0, edge_chamfer]]);
}
assert(seat_front - edge_chamfer + (total_w - dais_front_w) / 2 < base_l - dais_corner,
       "dais too short for its angled sides");

// Profile in the YZ plane extruded along +x.
module yz_extrude(w) rotate([90, 0, 90]) linear_extrude(w) children();
// Profile in the XZ plane extruded along +y.
module xz_extrude(d) translate([0, d, 0]) rotate([90, 0, 0]) linear_extrude(d) children();

// 45-degree pointed tunnel profile (prints without supports): straight sides, pointed top.
module pointed(u0, u1, top) {
    hw = (u1 - u0) / 2;
    polygon([[u0, -1], [u1, -1], [u1, max(0, top - hw)], [u0 + hw, top], [u0, max(0, top - hw)]]);
}

// Row of pointed cells side by side across x = [xa, xb], running from y0 to y1, from z0
// (0 = open at the bottom; above 0 = closed cells with a flat floor) up to `apex`.
module cell_row(xa, xb, y0, y1, apex, z0 = 0) {
    n  = max(1, round((xb - xa + cell_rib) / (cell_w + cell_rib)));
    cw = (xb - xa - (n - 1) * cell_rib) / n;
    if (cw > 4 && apex - z0 > 8 && y1 - y0 > 4)
        for (i = [0 : n - 1])
            translate([0, y0, z0 > 0 ? z0 : 0]) xz_extrude(y1 - y0)
                if (z0 > 0) intersection() {
                    pointed(xa + i * (cw + cell_rib), xa + i * (cw + cell_rib) + cw, apex - z0);
                    translate([xa - 1, 0]) square([xb - xa + 2, apex]);
                }
                else pointed(xa + i * (cw + cell_rib), xa + i * (cw + cell_rib) + cw, apex);
}

module name_2d(size)
    text(name_text, size = size, font = name_font, spacing = name_spacing,
         halign = "center", valign = "center");

// --- MODULE 1: DAIS, SEAT BLOCK AND SIDE FINS ---
function fin_top(y) = fin_height_back + (fin_height_front - fin_height_back) * (y - fin_y0) / (seat_front - fin_y0);

module fin_profile() {
    polygon([[fin_y0, 0], [seat_front, 0], [seat_front, fin_height_front], [fin_y0, fin_height_back]]);
}

module throne_base() {
  union() {
    difference() {
        union() {
            // Dais / footrest, undercut so it looks like it hovers
            lifted_prism(footrest_height, dais_lift, edge_round) round_corners_2d(edge_chamfer) dais_footprint();

            // Seat block (rounded corners seen from above; front top edge rounded below).
            // With fins on top, its corner radius matches the fins' so their corners line up.
            translate([seat_x0, 0, 0]) linear_extrude(seat_height)
                round_corners_2d(side_fins && edge_round > 0 ? edge_round : edge_chamfer)
                    square([seat_w, seat_front]);

            // Side fins, low at the front, rising to the backrest, all edges rounded
            // (they start a little below the seat top so their rounded bottoms are hidden)
            if (side_fins)
                for (x0 = [seat_x0, seat_x0 + seat_w - fin_width])
                    rounded_fin(x0);
        }

        // Seat pan between the fins, open at the front for the knees
        translate([seat_x0 + fin_width, seat_y0, seat_height - seat_pan_depth])
            cube([arm_gap, seat_front - seat_y0 + 1, seat_pan_depth + 1]);

        // Hand pockets: the arms hang straight down and the hands (gripper hands with
        // the thumb on the inside) rest on the pocket floor
        // With fins, the pocket's outer top edge slopes in at 45 degrees to the fin's inner
        // face, so the fin doesn't overhang the pocket flat (the hand's outer side is well
        // inside that slope; the extra pocket width is for the thumb on the inner side).
        if (hand_z < pan_z)
            for (side = [-1, 1]) {
                cx  = total_w / 2;
                xi  = side > 0 ? cx + hand_x0 : cx - hand_x0;                  // inner edge
                xo  = side > 0 ? cx + hand_x1 : cx - hand_x1;                  // outer edge
                xf  = side_fins ? (side > 0 ? min(xo, cx + arm_gap / 2) : max(xo, cx - arm_gap / 2)) : xo;
                s   = abs(xo - xf);                                             // slope height
                hull() {
                    translate([min(xi, xo), pocket_y0, hand_z])
                        chamfer_box([abs(xo - xi), pocket_y1 - pocket_y0, seat_height - hand_z - s], 3);
                    translate([min(xi, xf), pocket_y0, hand_z])
                        chamfer_box([abs(xf - xi), pocket_y1 - pocket_y0, seat_height - hand_z + 1], 3);
                }
            }

        // Heel recess at the bottom of the seat front, over the foot slots. Its ceiling rises
        // at 45 degrees toward the front, so it prints without supports (no flat lip).
        if (toe_kick_d > 0)
            translate([total_w / 2 - heel_hw, 0, 0]) yz_extrude(2 * heel_hw)
                polygon([[seat_front - toe_kick_d, footrest_height - eps],
                         [seat_front + 1, footrest_height - eps],
                         [seat_front + 1, footrest_height + toe_kick_h + toe_kick_d + 1],
                         [seat_front - toe_kick_d, footrest_height + toe_kick_h]]);

        // Foot slots in the footrest (they run back under the toe-kick)
        for (side = [-1, 1])
            translate([total_w / 2 + side * stance_center_to_center / 2 - foot_slot_w / 2,
                       foot_y0, footrest_height - foot_depth])
                chamfer_box([foot_slot_w, foot_slot_l, foot_depth + 1], 3);

        // Power-cable trough behind the robot's lower back, open out the back of the seat
        if (power_cable_drop)
            translate([total_w / 2 + power_jack_dx - power_jack_w / 2, -1, seat_height - power_trough_depth])
                chamfer_box([power_jack_w, trough_y1 + 1, power_trough_depth + 1], 3);

        // Backrest groove
        translate([seat_x0 + chair_wall_thick, groove_y0, seat_height - groove_depth])
            cube([seat_w - 2 * chair_wall_thick, groove_y1 - groove_y0, groove_depth + 1]);

        // Under-seat tunnels (open at the bottom, 45-degree pointed tops)
        if (under_seat_tunnels && tun_y1 > tun_y0 + 10 && tun_zt > 15) {
            // side to side, right through the base
            translate([-1, 0, 0]) yz_extrude(total_w + 2) pointed(tun_y0, tun_y1, tun_zt);
        }

        // Seat cells: rows of pointed cells running front to back. Tall between the hand
        // pockets (up to the seat deck), lower under the pockets (up to the pocket floors).
        // Three bands front to back: under the groove (lower, to keep the groove walls), the
        // open middle, and the strip above the heel recess (closed cells sitting on its roof).
        if (seat_cells) {
            cyA = groove_y1 + shell;                         // groove wall / middle
            cyB = seat_front - toe_kick_d - shell;           // middle / heel-recess strip
            cyC = seat_front - shell;
            kz  = heel_top + shell;                          // floor of the front cells (above the heel recess)
            cx  = total_w / 2;
            m   = hand_x0 - shell;
            gz  = seat_height - groove_depth - shell;        // under the groove
            for (band = [[shell, cyA, 0, gz], [cyA, cyB, 0, 99999], [cyB, cyC, kz, 99999]]) {
                cell_row(cx - m, cx + m, band[0], band[1], min(pan_z - deck_t, band[3]), band[2]);
                if (hand_z < pan_z)
                    for (side = [-1, 1])
                        cell_row(side > 0 ? cx + hand_x0 : cx - hand_x1,
                                 side > 0 ? cx + hand_x1 : cx - hand_x0,
                                 band[0], band[1], min(hand_z - shell, band[3]), band[2]);
            }
        }

        // Footrest cells: pointed channels running side to side under the feet
        if (dais_cells) {
            apex = footrest_height - foot_depth - 2.5;
            dy0  = seat_front + shell;
            dy1  = base_l - dais_corner - shell;
            dx0  = (total_w - dais_front_w) / 2 + dais_lift + shell;
            n    = max(1, floor((dy1 - dy0 + cell_rib) / (2 * apex + cell_rib)));
            cwd  = (dy1 - dy0 - (n - 1) * cell_rib) / n;
            if (apex > 3)
                for (i = [0 : n - 1])
                    translate([dx0, 0, 0]) yz_extrude(dais_front_w - 2 * (dais_lift + shell))
                        pointed(dy0 + i * (cwd + cell_rib), dy0 + i * (cwd + cell_rib) + cwd, apex);
        }

        // Diamond windows through the fins
        if (side_fins && fin_windows)
            for (x0 = [seat_x0, seat_x0 + seat_w - fin_width],
                 t = [0.22, 0.52]) {
                yc = fin_y0 + t * (seat_front - fin_y0);
                r  = min(fin_top(yc) / 2 - 5, (seat_front - fin_y0) * 0.13);
                if (r > 3)
                    translate([0, 0, seat_height + fin_top(yc) / 2]) {
                        translate([x0 - 1, 0, 0]) yz_extrude(fin_width + 2)
                            polygon([[yc - r, 0], [yc, r], [yc + r, 0], [yc, -r]]);
                        // stepped edge on both faces of the fin
                        if (cutout_indent)
                            for (xs = [x0 - 1, x0 + fin_width - indent_depth])
                                translate([xs, 0, 0]) yz_extrude(indent_depth + 1)
                                    ring_2d(indent_band) polygon([[yc - r, 0], [yc, r], [yc + r, 0], [yc, -r]]);
                    }
            }

        // Stepped edges round the base's other cut-outs
        if (cutout_indent) {
            // the side-to-side tunnel where it comes out of the sides of the seat
            if (under_seat_tunnels && tun_y1 > tun_y0 + 10 && tun_zt > 15)
                for (xs = [seat_x0 - 1, seat_x0 + seat_w - indent_depth])
                    translate([xs, 0, 0]) yz_extrude(indent_depth + 1)
                        ring_2d(indent_band) pointed(tun_y0, tun_y1, tun_zt);
            // hand pockets and power trough, where they open in the seat pan
            translate([0, 0, pan_z - indent_depth]) linear_extrude(indent_depth + eps)
                intersection() {
                    translate([seat_x0 + fin_width, seat_y0]) square([arm_gap, seat_front - seat_y0]);
                    ring_2d(indent_band) {
                        if (hand_z < pan_z)
                            for (side = [-1, 1])
                                translate([total_w / 2 + (side > 0 ? hand_x0 : -hand_x1), 0])
                                    chamf_rect(0, pocket_y0, hand_x1 - hand_x0, pocket_y1, 3);
                        if (power_cable_drop)
                            translate([total_w / 2 + power_jack_dx, 0])
                                chamf_rect(-power_jack_w / 2, -1, power_jack_w / 2, trough_y1, 3);
                    }
                }
            // foot slots
            translate([0, 0, footrest_height - indent_depth]) linear_extrude(indent_depth + 1)
                ring_2d(indent_band)
                    for (side = [-1, 1])
                        translate([total_w / 2 + side * stance_center_to_center / 2, 0])
                            chamf_rect(-foot_slot_w / 2, foot_y0, foot_slot_w / 2, foot_y0 + foot_slot_l, 3);
        }

        // Chamfer on the front top edge of each fin (only when edges aren't rounded)
        if (side_fins && fin_front_chamfer > 0 && edge_round <= 0)
            for (x0 = [seat_x0, seat_x0 + seat_w - fin_width])
                translate([x0 + fin_width / 2, seat_front, seat_height + fin_height_front])
                    rotate([45, 0, 0])
                        cube([fin_width + 2, fin_front_chamfer * sqrt(2), fin_front_chamfer * sqrt(2)], center = true);

        // Front top edge of the seat: rounded (or chamfered when edge_round = 0)
        if (edge_round > 0)
            // (between the fins: under each fin the fin's own rounded front carries on down)
            translate([side_fins ? seat_x0 + fin_width : seat_x0 - 1, seat_front, seat_height])
                round_edge_cutter_x(side_fins ? arm_gap : seat_w + 2, edge_round);
        else if (dais_chamfer > 0)
            translate([total_w / 2, seat_front, seat_height]) rotate([45, 0, 0])
                cube([seat_w + 2, 2 * sqrt(2), 2 * sqrt(2)], center = true);
        // Front top edge of the dais: chamfered only when edges aren't rounded (lifted_prism
        // rounds its whole top edge otherwise)
        if (dais_chamfer > 0 && edge_round <= 0)
            translate([total_w / 2, base_l, footrest_height]) rotate([45, 0, 0])
                cube([total_w + 2, dais_chamfer * sqrt(2), dais_chamfer * sqrt(2)], center = true);

        // Name plates: seat front (reads from the front) and back of the base (reads from behind)
        if (name_text != "") {
            front_z0 = front_lines_z0 + 2 * 5 + line_w;      // above the light lines
            translate([total_w / 2, seat_front + 1, (front_z0 + seat_height - 2) / 2])
                rotate([90, 0, 0]) linear_extrude(name_depth + 1) mirror([1, 0, 0])
                    name_2d(name_size_front);
            translate([total_w / 2, name_depth, seat_height * 0.45])
                rotate([90, 0, 0]) linear_extrude(name_depth + 1)
                    name_2d(name_size_back);
        }

        // Light lines: round the dais, across the seat front, along the outside of the fins
        if (light_lines) {
            lz = footrest_height * 0.55;
            translate([0, 0, lz]) linear_extrude(line_w)
                difference() { offset(delta = 1) dais_footprint(); offset(delta = -line_depth) dais_footprint(); }
            for (k = [0 : 2])
                translate([seat_x0 + fin_width + 6, seat_front - line_depth,
                           front_lines_z0 + k * 5])
                    cube([seat_w - 2 * fin_width - 12, line_depth + 1, line_w]);
            if (side_fins)
                for (side = [0, 1])
                    translate([side == 0 ? seat_x0 - 1 : seat_x0 + seat_w - line_depth, 0, seat_height])
                        yz_extrude(line_depth + 1)
                            polygon([[fin_y0 + 4, fin_height_back - 7],
                                     [seat_front - 4, fin_height_front - 7],
                                     [seat_front - 4, fin_height_front - 7 + line_w * 1.4],
                                     [fin_y0 + 4, fin_height_back - 7 + line_w * 1.4]]);
        }
    }
  }
}

// --- MODULE 2: WINGED BACKREST ---
// Built upright: back face at y=0, seat level at z=0. The back face is flat
// so the part prints lying on it with everything else pointing up.
module backrest_profile(w) {
    H = backrest_height;
    round_corners_2d(edge_round > 0 ? 3 : 0)
        polygon([[0, 0], [w, 0],
                 [w, H + wing_rise], [w - rib_width, H + wing_rise - wing_drop],
                 [w / 2 + spine_w / 2, H], [w / 2 - spine_w / 2, H],
                 [rib_width, H + wing_rise - wing_drop], [0, H + wing_rise]]);
}

// 2D shapes below use backrest XZ coordinates: x from the panel's left edge (the same x
// direction as the base), z above the seat.

// Rectangle with 45-degree chamfered corners.
module chamf_rect(x0, z0, x1, z1, c) {
    cc = max(0, min(c, (x1 - x0) / 2 - 0.1, (z1 - z0) / 2 - 0.1));
    polygon([[x0 + cc, z0], [x1 - cc, z0], [x1, z0 + cc], [x1, z1 - cc],
             [x1 - cc, z1], [x0 + cc, z1], [x0, z1 - cc], [x0, z0 + cc]]);
}

// Serial-cable port behind the jack at the top of the torso.
module serial_port_2d(w)
    translate([w / 2, 0]) chamf_rect(-serial_slot_w / 2, serial_z0, serial_slot_w / 2, serial_z1, port_chamfer);

// Power port: one angular window over the switch (left, seen from behind) and the jack
// (right), with the cable slot dropping out through the bottom under the jack.
module power_port_2d(w) {
    xl  = power_switch_dx - power_switch_w / 2;
    xsr = power_switch_dx + power_switch_w / 2;
    xjl = power_jack_dx - power_jack_w / 2;
    xr  = power_jack_dx + power_jack_w / 2;
    z0  = power_window_z0;
    c   = port_chamfer;
    zb  = power_cable_drop ? -groove_depth - 1 : z0 - 12;
    translate([w / 2, 0]) {
        hull() {
            chamf_rect(xl, z0, xsr, power_window_z1, c);
            chamf_rect(xjl, z0, xr, power_jack_z1, c);
        }
        // cable slot down to the bottom, square-ended at the bottom, 45-degree lead-in
        polygon([[xjl, zb], [xr, zb], [xr, z0 + c], [xjl, z0 + c]]);
        if (xjl - c > xl)
            polygon([[xjl - c, z0], [xjl, z0], [xjl, z0 - c]]);
    }
}

module rear_ports_2d(w) { serial_port_2d(w); power_port_2d(w); }

// Zigzag (Warren truss) struts in the bay between the left side rib and the left spine bar.
module truss_struts_left(w) {
    xa = rib_width - 1;
    xb = w / 2 - spine_w / 2 + 1;
    za = frame_w / 2 + 4;
    zb = backrest_height - frame_w;
    n  = truss_bays;
    for (i = [0 : n - 1]) {
        p = [i % 2 == 0 ? xa : xb, za + i * (zb - za) / n];
        q = [i % 2 == 0 ? xb : xa, za + (i + 1) * (zb - za) / n];
        hull() { translate(p) circle(d = strut_w, $fn = 16); translate(q) circle(d = strut_w, $fn = 16); }
    }
}

// The members that make up the backrest panel.
module backrest_members_2d(w) {
    H = backrest_height;
    // outer frame round the whole profile, plus a sill along the seat
    difference() { backrest_profile(w); offset(delta = -frame_w) backrest_profile(w); }
    square([w, frame_w + 4]);
    // side ribs
    square([rib_width, backrest_top]);
    translate([w - rib_width, 0]) square([rib_width, backrest_top]);
    // spine: the centre strip carrying the rear openings (which take up most of it)
    translate([w / 2 - spine_w / 2, 0]) square([spine_w, H + 1]);
    // zigzag struts, both sides
    truss_struts_left(w);
    translate([w, 0]) mirror([1, 0]) truss_struts_left(w);
    // bezels round the rear openings
    offset(delta = port_bezel) rear_ports_2d(w);
    // solid backing behind the head-rest wings, blending into the spine with 45-degree shoulders
    if (head_rest && head_rest_depth > 0)
        for (s = [-1, 1]) {
            xo = w / 2 + s * (wing_x0 + head_rest_w + 4);       // outer edge of the backing
            xs = w / 2 + s * (spine_w / 2 - 1);                 // just inside the spine edge
            d  = abs(xo - xs);
            hull() {
                translate([min(xo, xs), wing_z0 - 4]) square([d, wing_z1 - wing_z0 + 8]);
                translate([min(xs, xs + s * eps), wing_z0 - 4 - d]) square([eps, wing_z1 - wing_z0 + 8 + 2 * d]);
            }
        }
}

// Every opening in the backrest: truss windows and rear ports.
module backrest_openings_2d(w) {
    if (backrest_truss) difference() { backrest_profile(w); backrest_members_2d(w); }
    rear_ports_2d(w);
}

// Band of width `b` round 2D children, outside them.
module ring_2d(b) difference() { offset(delta = b, chamfer = true) children(); children(); }

module backrest_panel_2d(w) {
    if (backrest_truss) intersection() { backrest_profile(w); backrest_members_2d(w); }
    else backrest_profile(w);
}

module throne_backrest() {
    w     = seat_w;
    tab_x = chair_wall_thick + fit_clearance;
    tab_w = w - 2 * chair_wall_thick - 2 * fit_clearance;
    // Tongues into the groove (a full-width tab when the truss is off)
    tongue_w = 20;
    tongues = [tab_x + 12, w / 2 - spine_w / 2 + frame_w / 2, w / 2 - 16,
               w / 2 + spine_w / 2 - frame_w / 2, w - tab_x - 12];

    difference() {
        union() {
            // Panel, with the front edges of its outline rounded
            intersection() {
                xz_extrude(chair_wall_thick) backrest_panel_2d(w);
                front_rounded(chair_wall_thick, edge_round) backrest_profile(w);
            }

            // Tab or tongues into the groove (slightly short so the panel rests on the seat)
            if (backrest_truss)
                for (xc = tongues)
                    translate([max(tab_x, xc - tongue_w / 2), 0, -(groove_depth - 0.5)])
                        cube([min(tongue_w, tab_x + tab_w - max(tab_x, xc - tongue_w / 2)),
                              chair_wall_thick, groove_depth - 0.5 + eps]);
            else
                translate([tab_x, 0, -(groove_depth - 0.5)])
                    cube([tab_w, chair_wall_thick, groove_depth - 0.5 + eps]);

            // Side ribs standing proud of the panel, following the wing tops, front edges rounded
            for (x0 = [0, w - rib_width])
                front_rounded(chair_wall_thick + rib_depth, edge_round)
                    intersection() {
                        backrest_profile(w);
                        translate([x0, -1]) square([rib_width, backrest_top + 2]);
                    }

            // Raised bezels round the rear openings (on the front face, which prints facing up),
            // stopping at the seat top (the cable slot's bezel would otherwise hang below the
            // tongues and hit the seat)
            if (bezel_lip > 0)
                translate([0, chair_wall_thick - eps, 0]) xz_extrude(bezel_lip + eps)
                    intersection() {
                        difference() { offset(delta = port_bezel) rear_ports_2d(w); rear_ports_2d(w); }
                        translate([-1, 0]) square([w + 2, backrest_top + 1]);
                    }

            // Head-rest wings either side of the head, 45-degree chamfer on top
            if (head_rest && head_rest_depth > 0)
                for (s = [-1, 1])
                    translate([w / 2 + (s > 0 ? wing_x0 : -wing_x0 - head_rest_w),
                               chair_wall_thick - eps, wing_z0])
                        if (edge_round > 0) {
                            r = edge_round;
                            // rounded pads (sunk r into the panel so the back edges are hidden)
                            translate([r, 0, r]) minkowski() {
                                hull() {
                                    cube([head_rest_w - 2 * r, head_rest_depth - r + eps,
                                          wing_z1 - wing_z0 - head_rest_depth - 2 * r]);
                                    cube([head_rest_w - 2 * r, eps, wing_z1 - wing_z0 - 2 * r]);
                                }
                                sphere(r = r, $fn = 12);
                            }
                        } else
                            hull() {
                                cube([head_rest_w, head_rest_depth + eps, wing_z1 - wing_z0 - head_rest_depth]);
                                cube([head_rest_w, eps, wing_z1 - wing_z0]);
                            }
        }


        // Rear openings: serial cable, power switch, charging plug and cable
        translate([0, -1, 0]) xz_extrude(chair_wall_thick + rib_depth + bezel_lip + 2) rear_ports_2d(w);

        // Stepped edge round every opening on the front face (faces up when printing)
        if (cutout_indent)
            translate([0, chair_wall_thick - indent_depth, 0])
                xz_extrude(indent_depth + rib_depth + bezel_lip + 1)
                    intersection() { backrest_profile(w); ring_2d(indent_band) backrest_openings_2d(w); }

        // Name above the head (reads from the front)
        if (name_text != "" && name_above_head)
            translate([w / 2, chair_wall_thick + 1, (head_name_z0 + head_name_z1) / 2])
                rotate([90, 0, 0]) linear_extrude(name_depth + 1) mirror([1, 0, 0])
                    resize([spine_w - 10, 0], auto = [true, true]) name_2d(10);

        // Light lines down the ribs
        if (light_lines)
            for (m = [0, 1])
                translate([m == 0 ? 0 : w, chair_wall_thick + rib_depth - line_depth, 0]) mirror([m, 0, 0])
                    xz_extrude(line_depth + 1)
                        polygon([[rib_width / 2 - line_w / 2, 6],
                                 [rib_width / 2 + line_w / 2, 6],
                                 [rib_width / 2 + line_w / 2, backrest_height + wing_rise - wing_drop / 2 - 8],
                                 [rib_width / 2 - line_w / 2, backrest_height + wing_rise - wing_drop / 2 - 8]]);
    }
}

// Backrest laid on its flat back face, ready to print, turned so its height runs along x
// (the bed's long side): wing tips at x = 0, tongues at the far end, seat_w along y.
module backrest_print() {
    translate([0, seat_w, 0])
        rotate([0, 0, -90]) translate([0, backrest_top, 0])
            rotate([90, 0, 0])
                throne_backrest();
}

// --- RUN CONTROLLER ---
if (part_to_render == "base") {
    throne_base();
} else if (part_to_render == "backrest") {
    backrest_print();
} else if (part_to_render == "both") {
    throne_base();
    translate([total_w + print_spacing, 0, 0]) backrest_print();
} else if (part_to_render == "assembly") {
    color([0.85, 0.87, 0.90]) throne_base();
    color([0.85, 0.87, 0.90]) translate([seat_x0, groove_y0 + fit_clearance, seat_height])
        throne_backrest();

    // Preview only: % keeps the robot out of F6 renders and STL exports
    // Seated: back against the backrest, thighs on the seat pan, 90/90 pose
    if (robot_preview == "seated")
        translate([total_w / 2, hip_axis_y, hip_axis_z])
            % robonova(90 - recline, 90, -recline, 0, 0, recline);

    if (robot_preview == "evolution_stl")
        translate([total_w + model_display_offset, base_l / 2, model_z_offset])
            rotate([90, 0, 180])
                % import("../../Third-Party/3D-Models/Robonova-Evolution-GrabCAD/Robozak_VM_5-repaired.stl", convexity = 10);
} else if (part_to_render == "dimensions") {
    dimensions_sheet();
}

// --- DIMENSIONS SHEET ---
// Front and side views laid out flat with dimension lines, for a labelled image. Preview it
// (F5) or export a PNG looking from the front, e.g.:
//   openscad -o renders/throne_dimensions.png --imgsize=2000,1300 --projection=o
//            --camera=275,0,98,90,0,0,1190 -D part_to_render=\"dimensions\" Chair.scad
// Everything is laid out in the XZ plane, read from -y.
function r1(v) = round(v * 10) / 10;
overall_h      = seat_height + backrest_top;
dim_col        = [0.75, 0.10, 0.10];
dim_txt        = 7;

module assembled_throne() {
    throne_base();
    translate([seat_x0, groove_y0 + fit_clearance, seat_height]) throne_backrest();
}

// Text standing in the XZ plane, facing -y.
module dim_text(p, s, size = dim_txt, rot = 0, halign = "center", valign = "center")
    color(dim_col) translate([p.x, -400, p.y]) rotate([90, 0, 0]) rotate([0, 0, rot])
        linear_extrude(0.5) text(s, size = size, font = "Liberation Sans:style=Bold",
                                 halign = halign, valign = valign);

module dim_line(p0, p1, t = 0.8)
    color(dim_col) hull() for (p = [p0, p1]) translate([p.x, -400, p.y]) rotate([90, 0, 0])
        cylinder(d = t, h = 0.5, $fn = 8);

// Horizontal dimension from x0 to x1 at height z (end ticks, label above the line).
module dim_h(x0, x1, z, label) {
    dim_line([x0, z], [x1, z]);
    for (x = [x0, x1]) dim_line([x, z - 4], [x, z + 4]);
    dim_text([(x0 + x1) / 2, z + 6], label, valign = "bottom");
}

// Vertical dimension from z0 to z1 at x (end ticks, label beside the line, reading upward).
module dim_v(x, z0, z1, label, left = true) {
    dim_line([x, z0], [x, z1]);
    for (z = [z0, z1]) dim_line([x - 4, z], [x + 4, z]);
    dim_text([x + (left ? -6 : 6), (z0 + z1) / 2], label, rot = 90,
             valign = left ? "bottom" : "top");
}

// Thin extension line from an edge of the model to a dimension.
module ext(p0, p1) dim_line(p0, p1, 0.4);

module dimensions_sheet() {
    gap  = 140;                     // space between the two views
    sx   = total_w + gap;           // left edge of the side view
    seat_inner = arm_gap;

    // Front view: the throne turned to face the viewer (-y)
    color([0.85, 0.87, 0.90]) translate([total_w, 0, 0]) rotate([0, 0, 180]) assembled_throne();
    // Side view (robot's right side): front of the throne pointing right
    color([0.85, 0.87, 0.90]) translate([sx, 0, 0]) rotate([0, 0, -90]) assembled_throne();

    // ---- front view ----
    dim_h(0, total_w, -22, str("overall width ", r1(total_w)));
    ext([0, -26], [0, -2]); ext([total_w, -26], [total_w, -2]);
    dim_h(fin_width, total_w - fin_width, seat_height + fin_height_back + 14,
          str("between fins ", r1(seat_inner)));
    dim_v(-22, 0, overall_h, str("overall height ", r1(overall_h)));
    ext([-26, overall_h], [total_w / 2 - spine_w / 2, overall_h]);
    dim_v(total_w + 22, 0, seat_height, str("seat ", r1(seat_height)), left = false);
    ext([total_w + 2, seat_height], [total_w + 26, seat_height]);
    dim_text([total_w / 2, -48], "FRONT", size = 9);

    // ---- side view ----
    dim_h(sx, sx + base_l, -22, str("overall depth ", r1(base_l)));
    ext([sx, -26], [sx, -2]); ext([sx + base_l, -26], [sx + base_l, -2]);
    dim_h(sx, sx + seat_front, seat_height + fin_height_back + 14, str("seat block ", r1(seat_front)));
    dim_v(sx + base_l + 20, 0, footrest_height, str("footrest ", r1(footrest_height)), left = false);
    dim_v(sx + seat_front + 16, seat_height, seat_height + fin_height_front, str("fin ", r1(fin_height_front)), left = false);
    dim_v(sx - 22, seat_height, overall_h, str("backrest above seat ", r1(backrest_top)));
    ext([sx - 26, seat_height], [sx + 2, seat_height]);
    dim_text([sx + base_l / 2, -48], "SIDE", size = 9);

    // ---- notes ----
    b = base_print_size;
    k = backrest_print_size;
    dim_text([0, -78], "RoboNova-1 throne: main dimensions in mm", size = 8, halign = "left");
    dim_text([0, -94], str("Print 1, base (upright): ", r1(b.x), " x ", r1(b.y), " x ",
                           r1(b.z), " high"), size = 6, halign = "left");
    dim_text([0, -106], str("Print 2, backrest (flat on its back, length along the bed's ", bed_x, "): ",
                            r1(k.x), " x ", r1(k.y), " x ", r1(k.z), " high; bed ", bed_x, " x ",
                            bed_y, " x ", bed_z), size = 6, halign = "left");
    dim_text([0, -118], str("Seat recline ", recline, " deg, hands rest ", r1(seat_height - hand_z),
                            " below the seat top"), size = 6, halign = "left");
}
