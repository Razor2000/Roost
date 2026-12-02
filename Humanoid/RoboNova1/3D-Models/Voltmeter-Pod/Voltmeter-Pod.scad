// Voltmeter pod for the RoboNova-1: a holder for the 0.28" two-wire LED voltmeter (the one
// bought, Addons/Battery-LiFePO4 item 13b: 2.5-30 V, about 23 x 15 x 10 mm), so the battery
// volts show on the robot.
//
// Two printed parts:
//   pod - the meter slides in from behind against a front lip with a window for the digits
//   cap - presses into the back of the pod; a slot lets the two wires out, and its flat back
//         carries a reclosable fastener pad (3M Dual Lock) or double-sided foam tape
// Where: on the side wall of the LCD backpack (41 x 24 mm: the pod's back is 27 x 19 mm), or
// on the back cover. Its wires go into the robot lead, red to + after the fuse, black to -
// (Addons/Battery-LiFePO4/README.md, lead 6 wiring, the same for this meter).
//
// MEASURE YOUR METER FIRST (calipers): the board's width and height, the depth from the
// display's front to the back of the board, and the digits' window. Sellers' sizes vary by a
// millimetre or two. Print in PETG or PLA, 0.2 mm layers; the pod face down, the cap flat.

part = "assembly";   // ["assembly", "both", "pod", "cap"]

/* [The meter (measure yours)] */
m_w      = 23;     // board width
m_h      = 15;     // board height
m_d      = 10;     // display front to the back of the board (and its solder joints)
win_w    = 20;     // window for the three digits
win_h    = 10;
win_dx   = 0;      // window offset from the middle, if the digits aren't centred
wire_w   = 5;      // the two wires' exit

/* [Pod] */
wall     = 1.6;
lip      = 1.2;    // front lip in front of the display
fit      = 0.3;    // clearance round the meter
cap_t    = 2.0;    // cap plate
cap_plug = 2.5;    // how far the cap's plug goes into the pod
pad_d    = 0.6;    // fastener pad recess depth
r        = 1.5;
$fn      = 32;

in_w  = m_w + 2 * fit;
in_h  = m_h + 2 * fit;
out_w = in_w + 2 * wall;
out_h = in_h + 2 * wall;
pod_d = lip + m_d + cap_plug;            // the meter, then room for the cap's plug

module rbox(w, h, t, rr = r) {
    hull() for (x = [rr, w - rr], y = [rr, h - rr]) translate([x, y, 0]) cylinder(r = rr, h = t);
}

module pod() {                            // front face at z = 0
    difference() {
        rbox(out_w, out_h, pod_d);
        translate([wall, wall, lip]) cube([in_w, in_h, pod_d]);              // the meter's pocket
        // the window, chamfered outwards so the digits read from an angle
        hull() {
            translate([(out_w - win_w) / 2 + win_dx, (out_h - win_h) / 2, lip]) cube([win_w, win_h, 0.01]);
            translate([(out_w - win_w) / 2 + win_dx - lip, (out_h - win_h) / 2 - lip, -0.01]) cube([win_w + 2 * lip, win_h + 2 * lip, 0.01]);
        }
    }
}

module cap() {                            // flat back at z = 0, the plug upwards
    difference() {
        union() {
            rbox(out_w, out_h, cap_t);
            // the plug: a press fit into the pod's pocket (0.1 mm interference each side)
            translate([wall - 0.1 + fit, wall - 0.1 + fit, cap_t]) cube([in_w - 2 * fit + 0.2, in_h - 2 * fit + 0.2, cap_plug - 0.2]);
        }
        // a hollow in the plug for the board's solder joints and wires
        translate([wall + 2, wall + 2, cap_t]) cube([in_w - 4, in_h - 4, cap_plug]);
        // the wires' exit: through the plug and out along the back plate
        translate([(out_w - wire_w) / 2, -1, cap_t - 0.6]) cube([wire_w, wall + 3, cap_plug + 1]);
        translate([2, 2, -0.01]) cube([out_w - 4, out_h - 4, pad_d]);           // fastener pad recess
    }
}

module meter_ghost() {
    color("darkred") translate([wall + fit, wall + fit, lip]) cube([m_w, m_h, 7]);
    color("green") translate([wall + fit, wall + fit, lip + 7]) cube([m_w, m_h, m_d - 7]);
    color("red") translate([(out_w - win_w) / 2 + win_dx + 1, (out_h - win_h) / 2 + 1, lip - 0.05]) cube([win_w - 2, win_h - 2, 0.05]);
}

if (part == "pod") pod();
else if (part == "cap") cap();
else if (part == "both") { pod(); translate([out_w + 6, 0, 0]) cap(); }
else {                                    // assembly: the cap on the back, the meter inside
    color("orange") pod();
    meter_ghost();
    color("gold") translate([0, out_h, pod_d + cap_t]) rotate([180, 0, 0]) cap();
}
echo(str("Voltmeter pod: ", out_w, " x ", out_h, " mm face, ", pod_d + cap_t, " mm deep with the cap"));
