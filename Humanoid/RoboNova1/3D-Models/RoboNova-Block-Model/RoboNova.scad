// Servo-level model of a Hitec RoboNova-1, for checking fit, identifying servos and (later)
// building a simulation model (URDF). Not for printing.
//
// Every servo is drawn as an HSR-8498HB (40 x 20 x 36 mm body, horn and idler bosses bring
// it to 47 mm) labelled with its controller channel number, joined by gold brackets.
// This robot's extras are included: a Hitec "Robonova Grip L/R" #138080 hand on the left
// (ch 9) and, on the right, the previous owner's dart launcher on the grip servo (ch 15 aims,
// ch 16 fires).
//
// Every servo channel is its own joint: robonova_ch(a) takes 24 angles, one per channel
// (a[ch], degrees, 0 = the model's straight standing pose). Each body part ("link") is drawn
// in its own frame, so one link can be exported alone as an STL, and rn_echo_joints() prints
// every joint's position, axis and channel for a URDF generator. See README.md.
//
// Sizes come from a front-view reference photo (davidbuckley.net "RoboNova Servo
// Numbering", scaled to 305 mm tall) cross-checked against the Hitec manual on CD2
// (Third-Party\Install\CD2\manuals\robonova_robobasic\ROBONOVA-Manual-ENG.pdf), so expect +/- 5 mm
// errors. Values marked "EST" are estimates. Replace any value with a ruler measurement
// (MEASURING.md lists them, with a diagram).
//
// Checked against the manual's assembly pages (2026-11-09): leg servo layout (p.20-25),
// ankle and foot (p.18-19, 26-27), arms (p.28-30), shoulders and hip-roll servos (p.30-31).
// Re-measured 2026-11-11 from the scale drawing on p.10 and the photos on p.22, 25, 66-67:
// the leg pitch servos stand upright (they were drawn lying flat), and the thigh, shin,
// ankle, arm position and arm lengths changed by 4-15 mm. See the dimensions below.
// Still uncertain (worth a ruler check on the real robot; MEASURING.md):
//   - front-to-back sizes: the manual has no scale side view (foot length and position,
//     chest depth, how far the thighs stick out behind the hip axis when seated)
//   - the shoulder-pitch axis (hidden in the drawing) and the shoulder-pitch servo's body
//   - shaft position in the servo body: 10 mm from the end here, but the drawing's thigh
//     (56 mm between axes with the bodies touching) suggests about 12
//   - the torso, head, grip shell and dart launcher are simplified shapes (dart sizes from photos)
//   - the grip hand's lengths (no scale drawing of it; from photos)
//   - left grip on ch 9 (the owner's program suggests it; not traced)
//
// Origin: midpoint between the two hip-pitch axes.  x = robot's RIGHT, y = forward, z = up.
// Use from another file with:   use <RoboNova.scad>   then   robonova(...)  or  robonova_ch(...)
//
// Preview with F5 (not F6): the x-ray armour and colours only show in preview.

/* [Pose, degrees: both sides together] */
pose_hip      = 0;   // hip pitch (ch 3/21): + swings the thigh forward (90 = seated)
pose_knee     = 0;   // knee (ch 2/20): + bends the shin back (90 = seated)
pose_shoulder = 0;   // shoulder pitch (ch 6/12): + swings the whole arm forward
pose_roll     = 0;   // shoulder roll (ch 7/13): + lifts the arm out to the side
pose_elbow    = 0;   // elbow (ch 8/14): + bends the forearm in toward the body (sideways, NOT forward)
pose_hip_roll = 0;   // hip roll (ch 4/22): + swings the leg out to the side
pose_ankle_roll = 0; // ankle roll (ch 0/18): + tilts the foot the same way as hip roll +
                     //   (set it to -pose_hip_roll to keep the feet flat)
pose_grip     = 15;  // left grip thumb (ch 9): 0 = closed, + opens
pose_dart      = 0;   // dart launcher aim (ch 15, right grip servo): 0 = barrel along the forearm, + swings it outward
dart_loaded    = true; // the blue dart in the dart launcher (false: empty, as it's carried and simulated)
pose_recline  = 0;   // + tips the whole robot back about the hip axis (feet stay flat)
// The ankle pitch (ch 1/19) is set automatically to keep the feet flat on the ground.

// Any single channel, on top of the pose above: [[channel, degrees], ...], e.g. [[21, 30]]
// lifts only the right thigh. Same directions as above, per side.
channel_override = [];

/* [Display] */
xray       = true;   // see-through chest armour and grip shells, to show the servos inside
labels     = true;   // channel numbers on every servo (turn off when exporting STLs)
highlight  = -1;     // channel number to show in bright green (-1 = none)
servo_list = true;   // print a channel table in the console

/* [Export for simulation] */
// "all" = the whole robot. A link name draws just that part, in its own joint frame and
// unposed, ready for F6 + Export STL (turn labels off first).
part = "all"; // ["all", "dart", "torso", "L_hip", "L_thigh", "L_shin", "L_ankle", "L_foot", "R_hip", "R_thigh", "R_shin", "R_ankle", "R_foot", "L_shoulder", "L_upper_arm", "L_forearm", "L_thumb", "R_shoulder", "R_upper_arm", "R_forearm", "R_dart"]
joint_list = false;  // print the joint table (CSV) for the URDF generator
// Which pieces to draw, for the URDF's coloured meshes: "both", or only the gold "brackets",
// or only the rest ("body": servos, armour, hands). The URDF generator exports each link
// three ways: both (its collision shape and mass) and each on its own (its two colours).
bracket_part = "both"; // ["both", "brackets", "body"]

// Every colour goes through here, so an export can keep only the brackets or only the rest.
module paint(c, alpha = 1) {
    is_bracket = c == gold;
    if (bracket_part == "both" || (bracket_part == "brackets") == is_bracket) color(c, alpha) children();
}

if (part == "all")
    robonova_ch(rn_set(rn_pose(pose_hip, pose_knee, pose_shoulder, pose_elbow, pose_roll,
                               pose_recline, pose_grip, pose_dart, pose_hip_roll, pose_ankle_roll),
                       channel_override),
                pose_recline, xray = xray, labels = labels, highlight = highlight);
else if (part == "dart")
    rn_dart();                              // the dart on its own (meshes/dart.stl)
else
    rn_link_named(part, xray = xray, labels = labels, highlight = highlight);
if (servo_list) rn_echo_servos();
if (joint_list) rn_echo_joints();

// ---------- this robot's extras (edit to match yours) ----------
// Hands: "grip" = Hitec Grip #138080 (rubber shell round a servo, horn swings a thumb),
//        "dart"  = the same grip servo with the owner's dart launcher on its horn instead of the thumb,
//        "stock" = the fixed hand bracket.
// A file that uses this one can fit other hands by setting $rn_left_hand / $rn_right_hand
// (the throne, 3D-Models/Chair/Chair.scad, seats the robot with a grip on each hand).
function rn_left_hand()     = is_undef($rn_left_hand) ? "grip" : $rn_left_hand;
function rn_right_hand()    = is_undef($rn_right_hand) ? "dart" : $rn_right_hand;   // dart: on the front of the right hand, photos Media\3919-3922
function rn_left_grip_ch()  = 9;       // EST: the owner's program sets ch 9 with the left arm; Hitec/Trossen suggest 9 and 15
function rn_right_grip_ch() = 15;      // the owner's dart_aim routine swings ch 15 to aim the dart
function rn_extra_ch()      = 16;      // dart launcher trigger: Futaba S3115 micro servo (100 = unloaded, 160 = loaded)

// ---------- dimensions (mm) ----------
// Re-checked against the manual 2026-11-11. "drawing" = the scale back-view servo-layout
// drawing on manual p.10 (a CAD render; measured at 10.2 px/mm on a 6300 px render of the
// sheet, which makes the robot 306 mm tall: Hitec's spec is 12 in / 305 mm). "p.25" = the
// front photo of the assembled legs; "p.22" = the thigh servos on the knee bracket.
// The drawing is a back view, so it can't give front-to-back sizes: those come from the
// servo spec (p.11) or are marked EST.
// Legs. Each leg's three pitch servos STAND UPRIGHT (p.10, p.22, p.25): sticker face to the
// front, horns at the sides, 20 mm deep front to back. The hip-pitch servo hangs from its
// shaft at the top; the knee and ankle-pitch servos have their shafts at the bottom.
function rn_leg_gap()     = 7;    // gap between the legs (p.67 text: "approximately 8 mm"; drawing: 54 mm c-c legs)
function rn_leg_w()       = 47;   // leg width over the horns (servo spec 47; drawing 49.7 incl. bracket screws)
function rn_hip_x()       = rn_leg_gap() / 2 + rn_leg_w() / 2;  // hip axis to centre line = 27 (drawing 27.2)
function rn_leg_d()       = 23;   // leg depth: the servos' 20 mm + the knee bracket's front and back plates (p.22)
function rn_leg_front()   = 11.5; // pitch-servo axes to the front of the leg (shaft mid-depth + 1.5 mm plate)
function rn_leg_back()    = 11.5; // pitch-servo axes to the back of the leg (same)
function rn_thigh_len()   = 56;   // hip-pitch axis to knee axis (drawing 56.4: two 40 mm servos end to end, p.22)
function rn_shin_len()    = 46;   // knee axis to ankle-pitch axis (drawing 46.4)
function rn_ankle_to_sole() = 51.5; // ankle-pitch axis to sole (drawing 51.3)
function rn_ankle_plate() = 17;   // ankle-pitch axis to the ankle bracket's cross plate (drawing 16-20)
function rn_foot_w()      = 63;   // (drawing 64.0, photo 63)
function rn_foot_l()      = 100;  // the robot's overall depth (tape measure, 2026-11-27): the feet are its deepest part
function rn_foot_t()      = 13;   // foot block height (drawing 12-13)
function rn_foot_x_out()  = 7;    // feet sit further apart than the legs: 68 mm c-c (drawing 7.0)
function rn_foot_fwd()    = 7;    // foot centre ahead of the ankle axis (manual p.66) EST
function rn_hip_block_w() = 104;  // outer width across both hips incl. servo horns (drawing 104)
function rn_hip_roll_x()  = rn_hip_x(); // hip-roll servo (ch 4/22) shaft: over the leg's centre (drawing 27.1, p.31, p.67)
function rn_hip_roll_z()  = 40;   // hip-roll axis above the hip-pitch axis (drawing 39.7)

// Torso / head
function rn_waist_w()     = 74;   // (drawing 73.4)
function rn_waist_d()     = 50;   // EST
function rn_chest_w()     = 95;   // (drawing 95.0)
function rn_chest_back()  = 30;   // back plate behind the hip axis (manual p.66) EST
function rn_chest_front() = 60;   // front of the chest armour ahead of the hip axis (manual p.66) EST
function rn_waist_z0()    = 21;   // above hip axis (drawing 20: the hip plates)
function rn_chest_z0()    = 63;   // (drawing 63)
function rn_chest_z1()    = 117;  // top of the chest plate (drawing 117; the shoulder covers reach 123)
function rn_board_z0()    = 61;   // bottom of the MR-C3024 board (drawing: 61-110, 59 mm wide)
function rn_head_w()      = 35;   // (drawing 35)
function rn_head_h()      = 32;   // head top 151 above the hip axis (drawing)

// Arms (drawing: roll and elbow horns face back, so their centres show in the back view)
function rn_roll_drop()   = 20;   // shoulder-roll axis below the shoulder-pitch axis (calipers and ruler,
                                  //   2026-11-26, both sides; the drawing hides the pitch servo)
function rn_shoulder_z()  = 103.5 + rn_roll_drop(); // shoulder-pitch axis above the hip axis (roll axis: drawing 103.6)
function rn_shoulder_outer() = 82; // outside of the shoulder servo block (photo)
function rn_arm_x()       = 72;   // arm centre line = shoulder-roll axis (drawing 71.8 both sides)
function rn_shoulder_reach() = 17.5; // arm centre line to the shoulder-pitch horn face (drawing: shoulder
                                  //   bracket runs from about 54 mm out to the roll horn) EST
function rn_arm_w()       = 23;   // arm width, side to side (drawing 21-22 + screw heads)
function rn_arm_d()       = 47;   // arm depth: arm servo horns face front/back (servo spec)
function rn_upper_arm_len() = rn_roll_drop() + 46.5; // shoulder-pitch axis to elbow axis (roll to elbow: drawing 46.2-46.7)
function rn_forearm_len() = 88.5; // elbow axis to fingertip, stock hand (drawing 88.4-88.5)
function rn_grip_len()    = 100;  // elbow axis to fingertip with the Hitec grip EST (manual photos)
// Elbow axis to the grip servo's axis, at the hand end (ruler, 2026-11-26): the left grip 42, the
// right one (which carries the dart launcher) 62. side: -1 left, +1 right.
// With a grip on the right hand too (2026-12-04) its servo is taken to sit as the left one's does: not measured.
function rn_grip_drop(side) = rn_hand(side) == "dart" ? 62 : 42;
function rn_hand_len(t)   = t == "grip" || t == "dart" ? rn_grip_len() : rn_forearm_len();
function rn_has_grip()    = rn_left_hand() != "stock" || rn_right_hand() != "stock";
function rn_hand_w()      = rn_has_grip() ? 38 : rn_arm_w(); // thumb sticks out inward
function rn_hand_d()      = rn_has_grip() ? 54 : rn_arm_w(); // incl. thumb on the back horn
// Dart launcher (photos, tape measure; Sharp and Futaba sizes from their datasheets)
function rn_dart_len()     = 95;   // barrel, end to end (tape-measure photo Media/3920: about 95 mm)
// The barrel is about 10 mm across (Media/3920, against the tape), not the 15 mm a foam dart
// would need: it takes the blue printed darts in the case (Media/Private/003.mp4), not foam ones.
function rn_dart_barrel_od() = 10;  // estimate, +/- 1 mm
function rn_dart_bore()      = 7.5; // estimate: the dart's thin shaft (7 mm) slides in it
// The blue dart, from Media/Private/003.mp4 (two in the case), scaled so its thin shaft fits the bore.
// ALL ESTIMATES (+/- 15 %): measure a real one (3D-Models/RoboNova-Block-Model/MEASURING.md).
function rn_dart_head_d()    = 22;  // flat round head, with a thin dark pad on its face
function rn_dart_head_t()    = 6.5;
function rn_dart_thick_d()   = 8.3; // the shaft next to the head ...
function rn_dart_thick_len() = 25;
function rn_dart_thin_d()    = 7;   // ... steps down to this, the part that goes in the barrel
function rn_dart_thin_len()  = 39;
function rn_dart_collar_at() = 5;   // the cross collar: this far past the step
function rn_dart_collar_w()  = 12.7;// across its two lugs
function rn_dart_collar_t()  = 4;
function rn_dart_total()     = rn_dart_head_t() + rn_dart_thick_len() + rn_dart_thin_len();   // about 70 mm
function rn_dart_muzzle()  = 83;   // grip-servo axis to the muzzle, barrel along the forearm
function rn_dart_axis_y()  = 36;   // barrel axis, out in front of the grip-servo axis (horn side)
function rn_dart_front()   = rn_dart_axis_y() + rn_dart_barrel_od() / 2 + 13.5;  // how far the Sharp sensor reaches in front of the hand
function rn_dart_half_w()  = 44.5 / 2;  // widest part across the hand: the Sharp sensor
// Lowest point of the dart below the shoulder axis with the arm hanging and the dart at `aim`.
// How far a loaded dart sticks out past the muzzle (its head and thick shaft, and the collar).
function rn_dart_out() = rn_dart_total() - (rn_dart_thin_len() - rn_dart_collar_at() - rn_dart_collar_t());
function rn_dart_drop(aim = 0) = rn_upper_arm_len() + rn_grip_drop(rn_right_hand() == "dart" ? 1 : -1)
    + (rn_dart_muzzle() + (dart_loaded ? rn_dart_out() : 0)) * cos(aim);

// Servo HSR-8498HB (manual p.11: 40 x 20 x 47 mm incl. horn, 55 g, 10 kg.cm stall at 6 V,
// 180 deg max, 0.20 s/60 deg)
function rn_servo_l()     = 40;   // long side
function rn_servo_w()     = 20;
function rn_servo_h()     = 36;   // body, shaft direction
function rn_horn_t()      = 5.5;  // horn / idler boss height
function rn_shaft_off()   = 10;   // shaft from the near end
function rn_half()        = rn_servo_h() / 2 + rn_horn_t();   // shaft axis to horn face = 23.5

// Handy derived values for seating the model
function rn_seat_drop()   = rn_leg_back();       // hip axis above the seat when the thigh is horizontal (thigh rests on the knee bracket's back plate)
function rn_back()        = rn_chest_back();    // hip axis in front of the back plate
function rn_seated_sole() = rn_shin_len() + rn_ankle_to_sole() - rn_seat_drop(); // seat to sole, 90/90 pose

// Arm hanging straight down: bottom of the hand below the shoulder axis (longer hand of the two).
function rn_arm_drop() = rn_upper_arm_len() +
    max(rn_hand_len(rn_left_hand()), rn_hand_len(rn_right_hand()));

// Seated with the whole robot tipped back by `recline` degrees: how far the furthest-back
// point (top back corner of the chest) sits behind the hip axis.
function rn_back_reclined(recline) =
    rn_chest_back() * cos(recline) + rn_chest_z1() * sin(recline);

// ---------- channels ----------
// side = +1 is the robot's RIGHT (+x), -1 its LEFT (it faces +y, so +x is on its right).
function rn_leg_ch(side, i) = (side > 0 ? 18 : 0) + i;   // 0 ankle roll, 1 ankle pitch, 2 knee, 3 hip pitch, 4 hip roll
function rn_arm_ch(side, i) = (side > 0 ? 12 : 6) + i;   // 0 shoulder pitch, 1 shoulder roll, 2 elbow
function rn_grip_ch(side)   = side > 0 ? rn_right_grip_ch() : rn_left_grip_ch();
function rn_hand(side)      = side > 0 ? rn_right_hand() : rn_left_hand();
function rn_is_stock(ch)    = (ch >= 0 && ch <= 4) || (ch >= 6 && ch <= 8) ||
                              (ch >= 12 && ch <= 14) || (ch >= 18 && ch <= 22);

module rn_echo_servos() {
    names = ["L ankle roll", "L ankle pitch", "L knee", "L hip pitch", "L hip roll", "(spare)",
             "L shoulder pitch", "L shoulder roll", "L elbow", "", "", "",
             "R shoulder pitch", "R shoulder roll", "R elbow", "", "", "",
             "R ankle roll", "R ankle pitch", "R knee", "R hip pitch", "R hip roll", "(spare)"];
    for (ch = [0:23]) {
        n = ch == rn_left_grip_ch() && rn_left_hand() == "grip" ? "L grip thumb (Hitec #138080)"
          : ch == rn_right_grip_ch() && rn_right_hand() == "grip" ? "R grip thumb (Hitec #138080)"
          : ch == rn_right_grip_ch() && rn_right_hand() == "dart" ? "R grip servo: aims the dart launcher"
          : ch == rn_left_grip_ch() && rn_left_hand() == "dart" ? "L grip servo: aims the dart launcher (check: G6C is normally the right arm)"
          : ch == rn_extra_ch() ? "dart launcher trigger (Futaba S3115 micro servo)"
          : names[ch] == "" ? "(spare)" : names[ch];
        echo(str("ch ", ch < 10 ? " " : "", ch, "  ", ["G6A", "G6B", "G6C", "G6D"][floor(ch / 6)],
                 " #", ch % 6 + 1, "  ", n));
    }
}

// ---------- colours ----------
gold   = [0.80, 0.62, 0.15];
dark   = [0.22, 0.22, 0.24];
black  = [0.08, 0.08, 0.09];
rubber = [0.12, 0.12, 0.13];
alu    = [0.75, 0.75, 0.78];
extra_body = [0.40, 0.08, 0.40];         // servos added to the stock 16
hl_col = [0.30, 1.00, 0.30];
function rn_group_col(ch) =
    ch < 6  ? [0.35, 0.65, 1.00] :       // G6A left leg: blue
    ch < 12 ? [0.40, 0.90, 0.40] :       // G6B left arm: green
    ch < 18 ? [1.00, 0.60, 0.15] :       // G6C right arm: orange
              [1.00, 0.35, 0.35];        // G6D right leg: red

// ---------- servo ----------
// Drawn with the origin on the shaft axis, mid-body. `a` = direction the horn faces,
// `l` = direction the body runs from the shaft (both unit axis vectors, at right angles).
module rn_servo(ch, a, l, labels = true, highlight = -1) {
    y = cross(a, l);
    multmatrix([[l[0], y[0], a[0], 0], [l[1], y[1], a[1], 0], [l[2], y[2], a[2], 0], [0, 0, 0, 1]])
        rn_servo_local(ch, labels, highlight);
}

module rn_servo_local(ch, labels, highlight) {
    L = rn_servo_l(); W = rn_servo_w(); H = rn_servo_h(); o = rn_shaft_off();
    paint(ch == highlight ? hl_col : rn_is_stock(ch) ? black : extra_body)
        translate([-o, -W / 2, -H / 2]) cube([L, W, H]);
    paint(alu) {
        translate([0, 0, H / 2]) cylinder(d = 21, h = rn_horn_t(), $fn = 32);      // output horn
        translate([0, 0, -H / 2 - rn_horn_t()]) cylinder(d = 14, h = rn_horn_t(), $fn = 24); // idler
    }
    if (labels) paint(rn_group_col(ch)) {
        t = str(ch);
        cx = (L - o) - (L - o - 10.5) / 2;   // between the horn and the far end
        translate([cx, 0, H / 2 - 0.1])  rn_label(t);                         // horn face
        translate([cx, 0, -H / 2 + 0.1]) rotate([180, 0, 0]) rn_label(t);     // idler face
        translate([L / 2 - o, W / 2 - 0.1, 0])  rotate([-90, 0, 0]) rn_label(t);
        translate([L / 2 - o, -W / 2 + 0.1, 0]) rotate([90, 0, 0]) rn_label(t);
        translate([L - o - 0.1, 0, 0]) rotate([0, 90, 0]) rotate([0, 0, 90]) rn_label(t);
    }
}

module rn_label(t)
    linear_extrude(0.7) text(t, size = 7, font = "Liberation Sans:style=Bold",
                             halign = "center", valign = "center");

// Flat bracket plate between two points in a plane: `n` = plate normal axis ("x" or "y").
// Drawn as an open frame (like the real cut-out brackets) so the servo labels show through.
// `d1` = a different width at the p1 end.
module rn_plate(n, p0, p1, d, t = 1.5, rim = 4, d1 = -1) {
    e = d1 > 0 ? d1 : d;
    module disc(dd, tt) rotate(n == "x" ? [0, 90, 0] : [90, 0, 0])
        cylinder(d = dd, h = tt, center = true, $fn = 32);
    difference() {
        hull() { translate(p0) disc(d, t); translate(p1) disc(e, t); }
        if (min(d, e) > 3 * rim)
            hull() { translate(p0) disc(d - 2 * rim, t + 1); translate(p1) disc(e - 2 * rim, t + 1); }
    }
    for (p = [p0, p1]) translate(p) disc(10, t);   // horn mounting boss
}

// ---------- joints ----------
// One joint per servo channel. Each entry:
//   [name, channel, parent link, child link, origin, axis, min, max]
// origin = where the joint's axis sits in the parent link's frame (mm, zero pose);
// axis   = unit vector: a + angle turns the child right-handed about it.
// Links are [kind, side] (side -1 = robot's LEFT, +1 = RIGHT, 0 = centre).
// Every link frame is parallel to the robot's frame (x right, y forward, z up) at zero pose.
// min/max: the HSR-8498HB turns 180 deg at most (manual p.11); where each joint's zero sits
// within that isn't measured yet, so these are placeholders (+/-90).
function rn_ankle_roll_z() = -rn_ankle_to_sole() + 4 + rn_servo_w() / 2;  // below the ankle-pitch axis
function rn_roll_dx(s)     = s * (rn_hip_roll_x() - rn_hip_x());           // hip-roll shaft vs the leg

function rn_leg_joints(s) = [
    ["hip_roll",    rn_leg_ch(s, 4), ["torso", 0], ["hip", s],
        [s * rn_hip_roll_x(), 0, rn_hip_roll_z()], [0, -s, 0]],
    ["hip_pitch",   rn_leg_ch(s, 3), ["hip", s], ["thigh", s],
        [-rn_roll_dx(s), 0, -rn_hip_roll_z()], [1, 0, 0]],
    ["knee",        rn_leg_ch(s, 2), ["thigh", s], ["shin", s],
        [0, 0, -rn_thigh_len()], [-1, 0, 0]],
    ["ankle_pitch", rn_leg_ch(s, 1), ["shin", s], ["ankle", s],
        [0, 0, -rn_shin_len()], [1, 0, 0]],
    ["ankle_roll",  rn_leg_ch(s, 0), ["ankle", s], ["foot", s],
        [0, 0, rn_ankle_roll_z()], [0, -s, 0]]];

function rn_arm_joints(s) = concat([
    ["shoulder_pitch", rn_arm_ch(s, 0), ["torso", 0], ["shoulder", s],
        [s * rn_arm_x(), 0, rn_shoulder_z()], [1, 0, 0]],
    ["shoulder_roll",  rn_arm_ch(s, 1), ["shoulder", s], ["upper_arm", s],
        [0, 0, -rn_roll_drop()], [0, -s, 0]],
    ["elbow",          rn_arm_ch(s, 2), ["upper_arm", s], ["forearm", s],
        [0, 0, -(rn_upper_arm_len() - rn_roll_drop())], [0, s, 0]]],
    rn_hand(s) == "grip" ? [["grip", rn_grip_ch(s), ["forearm", s], ["thumb", s],
                             [0, 0, -rn_grip_drop(s)], [0, s, 0]]] :
    rn_hand(s) == "dart"  ? [["dart_aim", rn_grip_ch(s), ["forearm", s], ["dart", s],
                             [0, 0, -rn_grip_drop(s)], [0, -s, 0]]] : []);

function rn_joints() = [for (s = [-1, 1]) each concat(rn_leg_joints(s), rn_arm_joints(s))];

function rn_link_name(id) = id[1] == 0 ? id[0] : str(id[1] > 0 ? "R_" : "L_", id[0]);
function rn_links() = concat([["torso", 0]], [for (j = rn_joints()) j[3]]);
function rn_joint_min(j) = -90;   // placeholder, see above
function rn_joint_max(j) = 90;

// Angles for all 24 channels from the shared pose values (the old robonova() call).
// The ankle pitch keeps the feet flat on the ground.
function rn_pose(hip = 0, knee = 0, shoulder = 0, elbow = 0, roll = 0, recline = 0,
                 grip = 0, dart = 0, hip_roll = 0, ankle_roll = 0) =
    [for (ch = [0:23])
        let(leg = ch <= 4 ? ch : ch >= 18 && ch <= 22 ? ch - 18 : -1,
            arm = ch >= 6 && ch <= 8 ? ch - 6 : ch >= 12 && ch <= 14 ? ch - 12 : -1,
            s   = ch >= 12 ? 1 : -1)
        leg >= 0 ? [ankle_roll, -(hip - knee + recline), knee, hip, hip_roll][leg]
      : arm >= 0 ? [shoulder, roll, elbow][arm]
      : ch == rn_grip_ch(s) && rn_hand(s) == "grip" ? grip
      : ch == rn_grip_ch(s) && rn_hand(s) == "dart" ? dart
      : 0];

// Replace single channels: pairs = [[channel, degrees], ...]
function rn_set(a, pairs) =
    [for (ch = [0:23]) let(m = [for (p = pairs) if (p[0] == ch) p[1]])
        len(m) > 0 ? m[len(m) - 1] : a[ch]];

// Joint table for the URDF generator (mm and degrees; the generator converts to m / rad).
module rn_echo_joints() {
    echo("JOINT,name,channel,parent,child,x,y,z,axis_x,axis_y,axis_z,min_deg,max_deg");
    for (j = rn_joints()) {
        side = j[3][1];
        echo(str("JOINT,", side > 0 ? "R_" : "L_", j[0], ",", j[1], ",",
                 rn_link_name(j[2]), ",", rn_link_name(j[3]), ",",
                 j[4][0], ",", j[4][1], ",", j[4][2], ",",
                 j[5][0], ",", j[5][1], ",", j[5][2], ",",
                 rn_joint_min(j), ",", rn_joint_max(j)));
    }
}

// ---------- body ----------
// Old interface (used by 3D-Models\Chair\Chair.scad): shared angles for both sides.
module robonova(hip = 0, knee = 0, shoulder = 0, elbow = 0, roll = 0, recline = 0,
                grip = 0, dart = 0, xray = false, labels = true, highlight = -1,
                hip_roll = 0, ankle_roll = 0)
    robonova_ch(rn_pose(hip, knee, shoulder, elbow, roll, recline, grip, dart, hip_roll, ankle_roll),
                recline, xray, labels, highlight);

// a = 24 angles, one per channel (degrees). recline tips the whole robot back about the hip axis.
module robonova_ch(a, recline = 0, xray = false, labels = true, highlight = -1)
    rotate([recline, 0, 0]) rn_tree(["torso", 0], a, xray, labels, highlight);

// Draws a link, then every joint hanging off it, recursively.
module rn_tree(id, a, xray, labels, hl) {
    rn_link(id, xray, labels, hl);
    for (j = rn_joints()) if (j[2] == id)
        translate(j[4]) rotate(a = a[j[1]], v = j[5]) rn_tree(j[3], a, xray, labels, hl);
}

// One link alone, by name ("R_thigh"), in its own frame.
module rn_link_named(name, xray = false, labels = true, highlight = -1) {
    for (id = rn_links()) if (rn_link_name(id) == name) rn_link(id, xray, labels, highlight);
    if (len([for (id = rn_links()) if (rn_link_name(id) == name) 1]) == 0)
        echo(str("No link called ", name, ". Links: ", [for (id = rn_links()) rn_link_name(id)]));
}

module rn_link(id, xray, labels, hl) {
    k = id[0]; s = id[1];
    if      (k == "torso")     rn_link_torso(xray, labels, hl);
    else if (k == "hip")       rn_link_hip(s);
    else if (k == "thigh")     rn_link_thigh(s, labels, hl);
    else if (k == "shin")      rn_link_shin(s, labels, hl);
    else if (k == "ankle")     rn_link_ankle(s);
    else if (k == "foot")      rn_link_foot(s, labels, hl);
    else if (k == "shoulder")  rn_link_shoulder(s);
    else if (k == "upper_arm") rn_link_upper_arm(s, labels, hl);
    else if (k == "forearm")   rn_link_forearm(s, xray, labels, hl);
    else if (k == "thumb")     rn_grip_thumb(s);
    else if (k == "dart")       rn_dart_launcher(labels, hl);
}

// Torso: waist, chest, controller, head, and the servos fixed in it: shoulder pitch (6/12)
// and hip roll (4/22). Frame: the robot's origin.
module rn_link_torso(xray, labels, hl) {
    armour = xray ? 0.25 : 1;
    // Waist and chest armour
    paint(dark, armour) translate([-rn_waist_w() / 2, -rn_waist_d() / 2, rn_waist_z0()])
        cube([rn_waist_w(), rn_waist_d(), rn_chest_z0() - rn_waist_z0()]);
    paint(dark, armour) translate([-rn_chest_w() / 2, -rn_chest_back(), rn_chest_z0()])
        cube([rn_chest_w(), rn_chest_back() + rn_chest_front(), rn_chest_z1() - rn_chest_z0()]);
    // MR-C3024 controller on the back plate
    paint([0.10, 0.45, 0.20]) translate([-29.5, -rn_chest_back() + 2, rn_board_z0()])
        cube([59, 1.6, 49]);
    // Head with the blue eye
    paint(gold) translate([-rn_head_w() / 2, -rn_head_w() / 2, rn_chest_z1() + 2])
        cube([rn_head_w(), rn_head_w(), rn_head_h()]);
    paint([0.2, 0.5, 1]) translate([0, rn_head_w() / 2, rn_chest_z1() + 2 + rn_head_h() * 0.55])
        rotate([-90, 0, 0]) cylinder(d = 10, h = 2, $fn = 24);

    for (s = [-1, 1]) {
        // Shoulder-pitch servo (ch 6/12), fixed in the chest, horn facing out
        sx = rn_arm_x() - rn_shoulder_reach() - rn_horn_t() - rn_servo_h() / 2;
        translate([s * sx, 0, rn_shoulder_z()])
            rn_servo(rn_arm_ch(s, 0), [s, 0, 0], [0, 0, -1], labels, hl);
        // Hip-roll servo (ch 4/22) standing upright under the front body plate, horn facing
        // forward through it, body running up into the waist (manual p.31 front pelvis assembly)
        translate([s * rn_hip_roll_x(), 0, rn_hip_roll_z()])
            rn_servo(rn_leg_ch(s, 4), [0, 1, 0], [0, 0, 1], labels, hl);
    }
}

// ---------- legs ----------
// Leg (manual p.10, p.20-25): three pitch servos standing upright, sticker face to the front,
// horns on the sides (shaft 10 mm from one end of the 40 mm body, 20 mm deep front to back).
//   hip   = thigh bracket: a U with an ear on top. The U holds the hip-pitch horn and idler;
//           the ear is screwed to the hip-roll servo's horn, so it turns with hip roll
//   thigh = hip-pitch servo (3/21) + knee servo (2/20), bolted end to end by the gold
//           knee bracket (HR1B-0004)
//   shin  = ankle-pitch servo (1/19) with the two HR1B-0003 shin plates screwed to its sides,
//           hanging from the knee servo's horn and idler
//   ankle = ankle bracket (HR1B-0001) from the ankle-pitch horn down to the roll servo's horn
//   foot  = ankle-roll servo (0/18) lying in the foot tray

// Hip link. Frame: on the hip-roll axis.
module rn_link_hip(side) {
    h  = rn_half();
    cb = 20;                                         // top of the thigh bracket's U
    rx = rn_roll_dx(side);
    translate([-rx, 0, -rn_hip_roll_z()]) paint(gold) {
        for (x = [-1, 1]) hull() {
            translate([x * (h + 0.75), 0, 0]) rotate([0, 90, 0]) cylinder(d = 22, h = 1.5, center = true, $fn = 32);
            translate([x * (h + 0.75) - 0.75, -11, cb - 1.5]) cube([1.5, 22, 1.5]);
        }
        translate([-h - 1.5, -11, cb - 1.5]) cube([2 * h + 3, h + 12.5, 1.5]);
        hull() {                                     // the ear, on the roll servo's horn (front)
            translate([rx, h + 0.75, rn_hip_roll_z()]) rotate([90, 0, 0]) cylinder(d = 20, h = 1.5, center = true, $fn = 32);
            translate([-12, h, cb - 1.5]) cube([24, 1.5, 1.5]);
        }
    }
}

// Thigh link: the hip-pitch servo hanging from its shaft and the knee servo standing on its
// shaft, bodies end to end, joined by the knee bracket's front and back plates (HR1B-0004,
// p.22). Frame: on the hip-pitch axis.
module rn_link_thigh(side, labels, hl) {
    rn_servo(rn_leg_ch(side, 3), [side, 0, 0], [0, 0, -1], labels, hl);
    translate([0, 0, -rn_thigh_len()])
        rn_servo(rn_leg_ch(side, 2), [side, 0, 0], [0, 0, 1], labels, hl);
    paint(gold) for (y = [-1, 1])                                           // front and back
        translate([-rn_servo_h() / 2 - 1.5, y * (rn_servo_w() / 2 + 0.75) - 0.75, -rn_thigh_len() / 2 - 14])
            cube([rn_servo_h() + 3, 1.5, 28]);
}

// Shin link: shin plates (HR1B-0003) from the knee horn and idler down onto the sides of the
// ankle-pitch servo (ch 1/19), which stands on its shaft. Frame: on the knee axis.
module rn_link_shin(side, labels, hl) {
    h = rn_half();
    s = -rn_shin_len();
    paint(gold) for (x = [-1, 1]) {
        hull() {
            translate([x * (h + 0.75), 0, 0]) rotate([0, 90, 0]) cylinder(d = 22, h = 1.5, center = true, $fn = 32);
            translate([x * (h + 0.75) - 0.75, -10, s + 12]) cube([1.5, 20, 16]);
        }
        translate([x > 0 ? rn_servo_h() / 2 : -h, -8, s + 14]) cube([rn_horn_t(), 16, 12]);  // spacer
    }
    translate([0, 0, s])
        rn_servo(rn_leg_ch(side, 1), [side, 0, 0], [0, 0, 1], labels, hl);
}

// Ankle link: the ankle bracket (HR1B-0001, manual p.18-19), a double U. The upper U grips
// the ankle-pitch horn and idler (sides); the lower U, turned 90 deg, grips the roll servo's
// front horn and back idler. Frame: on the ankle-pitch axis.
module rn_link_ankle(side) {
    h  = rn_half();
    rz = rn_ankle_roll_z();
    xb = -rn_ankle_plate() - 1.5;                // underside of the bracket's cross plate
    paint(gold) {
        for (x = [-1, 1]) hull() {
            translate([x * (h + 2.25), 0, 0]) rotate([0, 90, 0]) cylinder(d = 22, h = 1.5, center = true, $fn = 32);
            translate([x * (h + 2.25), 0, xb + 0.75]) cube([1.5, 22, 1.5], center = true);
        }
        translate([-h - 3, -h - 1.5, xb]) cube([2 * h + 6, 2 * h + 3, 1.5]);
        for (y = [-1, 1]) hull() {
            translate([0, y * (h + 0.75), rz]) rotate([90, 0, 0]) cylinder(d = 22, h = 1.5, center = true, $fn = 32);
            translate([0, y * (h + 0.75), xb + 0.75]) cube([22, 1.5, 1.5], center = true);
        }
    }
}

// Foot link: ankle-roll servo (ch 0/18) lying in the foot tray, horn facing forward, body
// running outward; black tray (sole with a raised rim, chamfered toe and heel) with a gold
// plate inside. Frame: on the ankle-roll axis.
module rn_link_foot(side, labels, hl) {
    rz    = rn_ankle_roll_z();
    sole  = -rn_ankle_to_sole() - rz;            // relative to the roll axis
    floor = sole + 4;                            // top of the gold foot plate inside the tray
    rn_servo(rn_leg_ch(side, 0), [0, 1, 0], [side, 0, 0], labels, hl);
    translate([side * rn_foot_x_out(), rn_foot_fwd(), 0]) {
        fw = rn_foot_w(); fl = rn_foot_l();
        paint(gold) translate([-fw / 2 + 3, -fl / 2 + 3, floor - 1.5]) cube([fw - 6, fl - 6, 1.5]);
        paint(black) difference() {
            hull() {
                translate([-fw / 2, -fl / 2 + 6, sole]) cube([fw, fl - 12, rn_foot_t()]);
                translate([-fw / 2, -fl / 2, sole]) cube([fw, fl, rn_foot_t() - 6]);
            }
            translate([-fw / 2 + 3, -fl / 2 + 3, floor - 1.5]) cube([fw - 6, fl - 6, rn_foot_t()]);
        }
    }
}

// ---------- arms ----------
// Arm joints (manual p.10 servo layout, back view): the shoulder-pitch servo's horn
// faces sideways (arm swings forward/back), but the shoulder-roll and elbow servo
// horns face front/back, so those two joints swing the arm sideways in the chest plane.

// Shoulder link: the bracket from the shoulder-pitch horn round to the roll servo's horn
// and idler. Frame: on the shoulder-pitch axis, at the arm's centre line.
module rn_link_shoulder(side) {
    h = rn_half();
    rd = rn_roll_drop();
    paint(gold) {
        r  = rn_shoulder_reach();
        px = -side * (r - 0.75);                       // against the shoulder horn
        translate([px, 0, 0]) rotate([0, 90, 0]) cylinder(d = 24, h = 1.5, center = true, $fn = 32);
        translate([px, 0, 7]) cube([1.5, 24, 10], center = true);
        translate([side > 0 ? -r : -rn_arm_w() / 2, -h - 3.75, 10.5])
            cube([r + rn_arm_w() / 2, 2 * h + 7.5, 1.5]);
        for (y = [-1, 1]) rn_plate("y", [0, y * (h + 3), 11], [0, y * (h + 3), -rd], 22);
    }
}

// Upper-arm link: the shoulder-roll servo (ch 7/13), horn facing back, and the plates down
// to the elbow horn. Frame: on the shoulder-roll axis.
module rn_link_upper_arm(side, labels, hl) {
    h = rn_half();
    el = -(rn_upper_arm_len() - rn_roll_drop());
    rn_servo(rn_arm_ch(side, 1), [0, -1, 0], [0, 0, -1], labels, hl);
    paint(gold) for (y = [-1, 1]) {
        rn_plate("y", [0, y * (h + 0.75), -20], [0, y * (h + 0.75), el], 22);
        translate([-6, y > 0 ? rn_servo_h() / 2 : -h, -26]) cube([12, rn_horn_t(), 10]);
    }
}

// Forearm link: the elbow servo (ch 8/14), horn facing back, and the hand: grip shell with
// its servo (the thumb is its own link), the dart hand's grip servo, or the stock hand.
// Frame: on the elbow axis.
module rn_link_forearm(side, xray, labels, hl) {
    rn_servo(rn_arm_ch(side, 2), [0, -1, 0], [0, 0, -1], labels, hl);
    if (rn_hand(side) == "grip") rn_grip(side, 0, xray, labels, hl, thumb = false);
    else if (rn_hand(side) == "dart")
        // grip servo without the thumb, horn facing front; the dart pivots on it
        rn_grip(side, 0, xray, labels, hl, thumb = false, fingers = false, horn_front = true);
    else rn_stock_hand();
}

// Stock hand: bracket (HR1B-0011) and black hand below the elbow servo.
module rn_stock_hand() {
    paint(gold) for (y = [-1, 1])
        translate([-rn_arm_w() / 2 + 2, y > 0 ? rn_servo_h() / 2 : -rn_servo_h() / 2 - 1.5, -40])
            cube([rn_arm_w() - 4, 1.5, 22]);
    paint(dark) translate([-(rn_arm_w() - 3) / 2, -14, -rn_forearm_len()])
        cube([rn_arm_w() - 3, 28, rn_forearm_len() - 32]);
}

// Hitec Robonova Grip L/R #138080: a black rubber shell screwed round a servo below the
// elbow; the servo horn swings the thumb against fixed fingers. Thumb on the inner side,
// opening toward the body (manual photos). Shapes EST.
// The grip servo's shaft is at the hand end, with its body running back up toward the elbow
// (photos Media\3919-3920). Drawn in the elbow frame.
module rn_grip(side, grip, xray, labels, hl, thumb = true, fingers = true, horn_front = false) {
    gz = -rn_grip_drop(side);
    tip = -rn_grip_len();
    inn = -side;                         // +x direction pointing toward the body
    // Bracket from the elbow servo to the grip
    paint(gold) for (x = [-1, 1]) translate([x * 11 - 0.75, -9, -32]) cube([1.5, 18, 12]);
    // Grip servo
    translate([0, 0, gz]) rn_servo(rn_grip_ch(side), [0, horn_front ? 1 : -1, 0], [0, 0, 1], labels, hl);
    // Rubber shell, with fixed fingers on the outer side
    paint(rubber, xray ? 0.45 : 1) {
        hull() for (x = [-12, 12], y = [-19, 19], z = [gz + 32, gz - 12.5])
            translate([x, y, z]) sphere(r = 2.5, $fn = 12);
        if (fingers) hull() {
            translate([-inn * 13 - 0.5, -14, gz - 18]) cube([1, 28, 6]);
            translate([inn * 2 - 0.5, -12, tip + 3]) cube([1, 24, 1]);
            translate([-inn * 10, 0, tip + 4]) rotate([90, 0, 0]) cylinder(r = 4, h = 24, center = true, $fn = 16);
        }
    }
    if (thumb) translate([0, 0, gz]) rotate([0, side * grip, 0]) rn_grip_thumb(side);
}

// Thumb link: on the grip servo's horn, swinging about the grip axis. Frame: on the grip axis.
module rn_grip_thumb(side) {
    h = rn_half();
    gz = -rn_grip_drop(side);
    tip = -rn_grip_len();
    inn = -side;
    paint(rubber) {
        translate([0, -h - 1.5, 0]) rotate([90, 0, 0]) cylinder(d = 18, h = 3, center = true, $fn = 24);
        hull() {
            translate([0, -h - 1.5, -6]) cube([6, 3, 6], center = true);
            translate([inn * 16, -6, -14]) cube([5, 12, 8], center = true);
        }
        hull() {
            translate([inn * 16, 0, -14]) cube([5, 14, 8], center = true);
            translate([inn * 15, 0, tip - gz + 10]) cube([5, 14, 4], center = true);
            translate([inn * 8, 0, tip - gz + 4]) rotate([90, 0, 0]) cylinder(r = 3, h = 14, center = true, $fn = 16);
        }
    }
}

// The previous owner's spring-loaded dart launcher (photos Media\3919-3922). A 3D-printed U-bracket
// clamps the grip servo's horn (front) and idler (back, cross-hair cap), so the whole dart
// pivots on ch 15. Drawn in the grip-servo frame, barrel along -z (along the forearm),
// dart in front of the hand (+y), on the horn.
// Shapes from the photos, sizes +/- 5 mm.
module rn_dart_launcher(labels = true, hl = -1) {
    h  = rn_half();
    yb = rn_dart_axis_y();                // barrel axis
    zt = rn_dart_len() - rn_dart_muzzle(); // barrel's back end above the pivot
    zm = -rn_dart_muzzle();               // muzzle
    printed = [0.17, 0.17, 0.18];
    paint(printed) {
        // horn-side plate with the round boss on the horn
        hull() {
            translate([0, h + 1.5, 0]) rotate([90, 0, 0]) cylinder(d = 24, h = 3, center = true, $fn = 32);
            translate([-10, h, -26]) cube([20, 3, 4]);
        }
        // idler-side plate with the cross-hair cap
        hull() {
            translate([0, -h - 1.5, 0]) rotate([90, 0, 0]) cylinder(d = 16, h = 3, center = true, $fn = 24);
            translate([-8, -h - 3, -26]) cube([16, 3, 4]);
        }
        translate([0, -h - 3.5, 0]) rotate([90, 0, 0]) difference() {
            cylinder(d = 16, h = 1, center = true, $fn = 24);
            for (a = [0, 90]) rotate([0, 0, a]) cube([12, 2, 2], center = true);
        }
        // bridge under the end of the grip shell, joining the two plates
        translate([-8, -h - 3, -26]) cube([16, yb + h + 3, 4]);
        // body joining the plate to the barrel and sensor
        translate([-10, h + 3, -30]) cube([20, yb - h - 3, 26]);
        // perforated barrel (about 10 mm across: Media/3920)
        difference() {
            translate([0, yb, zm]) cylinder(d = rn_dart_barrel_od(), h = rn_dart_len(), $fn = 32);
            translate([0, yb, zm - 1]) cylinder(d = rn_dart_bore(), h = rn_dart_len() + 2, $fn = 32);
            for (z = [zm + 8 : 9 : zt - 10]) translate([0, yb, z]) rotate([0, 90, 0])
                cylinder(d = 3, h = 20, center = true, $fn = 8);
        }
        // power-symbol emblem on the front of the body
        translate([6, h + 3, -30 - 0.6]) linear_extrude(0.8) difference() {
            circle(d = 7, $fn = 24); circle(d = 5, $fn = 24); translate([-1, 1]) square([2, 3]);
        }
    }
    // the dart, loaded: its thin end pushed into the barrel (against the spring) up to the
    // cross collar, the head out past the muzzle. HOW it loads is a guess from its shape.
    if (dart_loaded)
        translate([0, yb, zm + rn_dart_thin_len() - rn_dart_collar_at() - rn_dart_collar_t()])
            rotate([180, 0, 0]) rn_dart();
    // Sharp IR distance sensor (44.5 x 13.5 x 13 mm) on top of the barrel, looking along it
    translate([0, yb + rn_dart_barrel_od() / 2, -47]) {
        paint([0.25, 0.25, 0.27]) translate([-22.25, 0, 0]) cube([44.5, 13.5, 13]);
        paint(black) for (x = [-11, 11]) translate([x, 6.75, -0.5]) cylinder(d = 9, h = 1, $fn = 20);
        paint("white") translate([-4, 13.5, 6]) cube([8, 3, 6]);   // 3-pin JST plug
    }
    // Futaba S3115 micro servo (ch 16), the trigger catch, beside the barrel
    translate([rn_dart_barrel_od() / 2, yb - 14.25, zm]) rn_micro_servo(rn_extra_ch(), labels, hl);
}

// The blue printed dart (Media/Private/003.mp4: two in the case), tip at z = 0, head at the top.
// Sizes: rn_dart_* above, all estimates until one is measured.
module rn_dart() {
    blue = [0.20, 0.62, 0.90];
    thin = rn_dart_thin_len();
    thick = rn_dart_thick_len();
    paint(blue) {
        cylinder(d = rn_dart_thin_d(), h = thin, $fn = 24);                         // the thin shaft
        translate([0, 0, thin]) cylinder(d = rn_dart_thick_d(), h = thick, $fn = 24); // the thick shaft
        // the cross collar: two lugs across the shaft, a little before the step
        translate([0, 0, thin - rn_dart_collar_at() - rn_dart_collar_t() / 2])
            for (a = [0, 90]) rotate([0, 0, a]) cube([rn_dart_collar_w(), 3, rn_dart_collar_t()], center = true);
        translate([0, 0, thin + thick]) cylinder(d = rn_dart_head_d(), h = rn_dart_head_t() - 1, $fn = 40);  // the head
    }
    paint([0.1, 0.1, 0.1]) translate([0, 0, thin + thick + rn_dart_head_t() - 1])
        cylinder(d = rn_dart_head_d() - 2, h = 1, $fn = 40);                        // its dark pad
}

// Futaba S3115 micro servo (28.5 x 13 x 33.8 mm), body along z from 0 up, horn at the bottom.
module rn_micro_servo(ch, labels = true, hl = -1) {
    paint(ch == hl ? hl_col : extra_body) cube([13, 28.5, 31]);
    paint(black) translate([6.5, 7, -3]) {
        cylinder(d = 6, h = 3, $fn = 16);
        translate([-12, -2, 0]) cube([12, 4, 1.5]);   // horn arm reaching under the barrel
    }
    if (labels) paint(rn_group_col(ch)) {
        translate([13 - 0.1, 14.25, 15.5]) rotate([0, 90, 0]) rotate([0, 0, 90]) rn_label(str(ch));
        translate([6.5, 28.5 - 0.1, 15.5]) rotate([-90, 0, 0]) rotate([0, 0, 180]) rn_label(str(ch));
    }
}
