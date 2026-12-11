# Battery upgrade: 2S LiFePO4

Replacing the worn stock pack (6 V, 1,000 mAh, 5-cell NiMH, about 2005) with a **2-cell LiFePO4**
pack. Written 2026-11-09, when the robot connected to roboBASIC but failed whenever the servos
switched on (step 18 in `..\..\Getting-Started.md`), most likely because the old pack's voltage
sags under load.

## Why 2S LiFePO4

The HSR-8498HB servos are rated **6.0-7.4 V**, with a stall current of 1.2 A each at 6 V
(Hitec's specification, `..\..\Third-Party\Docs\HSR-8498HB-General-Specification-050623.pdf`).

| Battery | Full → empty | Fits 6.0-7.4 V? |
|---|---|---|
| Stock 5-cell NiMH | about 7.2 → 5.5 V | yes (original) |
| **2S LiFePO4** | **7.2 → 6.0 V**, about 6.6 V most of the time | **yes, without a regulator** |
| 2S LiPo | 8.4 → 6.0 V | only through a 6-7.4 V regulator (Hitec's approved route) |
| 4S LiPo | 16.8 → 12 V | no |

LiFePO4 holds its voltage well under load, is lighter than NiMH for the same capacity, and is a
safer chemistry than LiPo. The catch is that it **must be charged off the robot**, on a LiFePO4
charger.

## Hardware

| Item | What to look for | Notes |
|---|---|---|
| **2S LiFePO4 pack** | 6.6 V nominal, **1,100-2,000 mAh**, **at least 10 A continuous** (for example 1,100 mAh at 10C or more), with a **balance lead** | Must fit the battery bay: measure it first (step 2). Common output plugs: XT30 or Deans/T-plug. |
| **LiFePO4 balance charger** | A hobby charger with a **LiFe / LiFePO4 mode** (3.6 V per cell) | Not the Hitec charger, and **never** the robot's charging socket |
| **Robot-end plug** | 2-pin plug matching the board's battery socket: most likely **JST VH (3.96 mm pitch)**, to be confirmed in step 2 | Buy it with leads already crimped ("pigtail") if you can |
| **Battery-end plug** | Matching the pack's output plug (for example an XT30 pigtail) | |
| Wire, heat-shrink, solder | 18-20 AWG silicone wire if extending | |
| Optional: **inline fuse** | 10 A blade or glass fuse in the + lead | Protects the wiring if something shorts |
| Optional: **voltage alarm** | An *adjustable* cell alarm on the balance lead, set to about **3.0 V per cell** | Plain LiPo alarms (3.3 V) beep almost constantly on LiFePO4 |
| Multimeter | | You already have one |

### Power budget: what your robot draws

| Load | Typical | Peak |
|---|---|---|
<!-- the physics HUD's power estimates use these figures: Humanoid/RoboNova1/robot.json "electrics" -->
| 16 main servos (HSR-8498HB) | 0.1–0.3 A each holding; 2–5 A total standing | **8–12 A** in short bursts (stall 1.2–1.5 A each) |
| 3 extras: left grip, dart launcher aim (HSR-8498HB), dart trigger (Futaba S3115) | small; **dart launcher aim** holds the dart launcher's weight | +2–3 A |
| Sensors, LCD, IR, Bluetooth | **0.2–0.3 A in total** | small |

The sensors hardly matter. **The short servo bursts do**, so the pack needs low internal
resistance (a high C rating), and the wiring needs to be short and thick. In order of
value:
1. a LiFePO4 pack rated **20C or more**
2. the **capacitor in the robot lead** (below)
3. **18 AWG** leads with XT30 plugs
4. software that avoids many servos jumping at once: `Owner-Safe-Start` already powers up in
   stages and keeps the dart trigger off until needed

**Measure** your actual peaks with the bench supply and watt meter (below) before buying.

**Measured 2026-11-18** (robot-tested; bench supply at about 6.0 V through the GT Power watt
meter; the 2009 build as found, standing still in its pose; filmed in `Media/Private/18-11-2026/005.mp4`):

| Reading | Value |
|---|---|
| Current, standing still | **0.76–0.84 A** at 5.98 V (4.5–4.8 W) |
| Peak current | 0.92 A (peak power 5.5 W) |
| Lowest voltage | 5.97 V |

That's **well under the 2–5 A guessed above** for standing: about 0.05 A a servo, not
0.1–0.3 A. Moving, and above all getting up, will draw far more. Still to measure: the peaks
during a walk, a sit/stand and a get-up, with the bench power test
(`../../Mission/Power-Test.md`).

**Board voltage note:** Hitec's 2008 pinout gives the MR-C3024's input as 4.5–6.0 V, but
the stock NiMH already starts at about 7.2 V, as does a full LiFePO4. Don't go higher:
**no 2S LiPo** straight onto the board.

### Buying it at Wheelspin Models (checked 2026-11-10)

The robot needs a pack that **fits the battery bay** (measure it first: step 2) and can
deliver **10–15 A peaks**. These Wheelspin packs suit it:

| Pack | Price | Size (mm), weight | Rating | Plug | Notes |
|---|---|---|---|---|---|
| **[Spektrum LiFe 2200 mAh 2S](https://wheelspinmodels.co.uk/i/spektrum-life-receiver-battery-2200mah-2s-249725/)** (SPMB2200LFRX) | £37.99 | 70 × 49 × 21, 132 g | **20C (44 A)**, stated | EC3 + JST-XH balance | **First choice** if it fits: compact and properly rated. Cut off the EC3 and fit XT30, or use an adapter. |
| [Spektrum LiFe 3000 mAh 2S](https://wheelspinmodels.co.uk/i/spektrum-life-receiver-battery-3000mah-2s-244416/) (SPMB3000LFRX) | £56.99 | 70 × 50 × 21, 132 g | 20C (60 A) | EC3 + JST-XH | Same size, longer run time, more money |
| **[Radient LiFe 2S 2100 mAh 15C](https://wheelspinmodels.co.uk/i/radient-life-2s-6.6v-2100mah-15c-futaba-hitec-374674/)** | £17.57 | 95 × 43 × 13, 90 g | 15C (31 A) | Futaba/Hitec TX | **Budget choice**: thin and light, rating enough. Re-terminate with XT30. |
| [Radient LiFe 2S 3000 mAh 30C XT60](https://wheelspinmodels.co.uk/i/radient-life-2s-6.6v-3000mah-30c-xt60-futaba-374676/) | £25.64 | 140 × 46 × 12, 168 g | 30C | XT60 | Excellent value, but **probably too long** (140 mm) for the bay |
| [LRP LiFePo 1700 mAh 6.6 V, 2/3A straight](https://wheelspinmodels.co.uk/i/lrp-lifepo-1700mah-6.6v-receiver-battery-pack-305697/) | £24.69 | 85 × 30 × 18, 80 g | not stated | + XHR balance | Narrow stick shape; ask Wheelspin for its current rating first |

**Charger:** the **[SkyRC Imax B6 Mini](https://wheelspinmodels.co.uk/i/imax-b6-mini-charger-6a-60w-dc-215452/)**
(£38.12) charges LiFe packs (1–6 cells) with balancing. It runs from **11–18 V DC**, so
**your bench power supply can power it** (set it to 12–15 V).

**Plugs:** [XT30 connector set, 2 pairs](https://wheelspinmodels.co.uk/i/xt30-connector-set-whs-2-pairs-295904/) (£2.84).

## Steps

**1. Confirm the battery is the problem.** Run the robot from a bench supply set to about
7.0 V with a 3 A or higher current limit, on the battery socket (check polarity twice), and try
step 18 again. If it now works, the old pack is the fault.

**2. Measure before buying.**
- **The battery bay** (cover on the underside, two thumbscrews): length, width and depth. Also
  weigh the old pack; staying close to its weight and position keeps the robot's balance.
- **The plug:** look for moulded markings ("JST", "VH"), then measure from one pin's centre to
  the other's:

  | Pin spacing | Connector |
  |---|---|
  | 3.96 mm | JST VH (most likely) |
  | 4.2 mm | Molex Mini-Fit Jr |
  | 2.5 mm | JST XH or Molex 2.5 mm (rated only about 3 A, so unlikely) |

- **Polarity:** with the multimeter on the old pack's plug, note which pin is **+**. Draw it.

**3. Make the adapter lead:** robot-end plug → (optional fuse) → battery-end plug.
- Red to the + pin you noted in step 2, black to −.
- Heat-shrink every joint.
- **Check it with the multimeter** before it goes near the robot: plug the charged pack into
  the adapter and confirm + and − are on the right pins of the robot-end plug.

**4. Charge the pack off the robot** on the LiFePO4 charger in **LiFe mode**, using the balance
lead. A full pack reads about **7.0-7.2 V** (3.5-3.6 V per cell).

**5. Stop the robot's charger being used by mistake.** Put tape or a label over the robot's
charging socket ("LiFePO4: charge off-robot") and put the Hitec charger away. The socket charges
whatever is plugged into the battery socket, as if it were NiMH.

**6. Fit the pack.** Robot switched off, pack in the bay, adapter plugged into the board's
battery socket. Keep the leads away from moving joints.

**7. First power-up.** Robot on its back on a towel, hand near the switch. Switch on: with the
safe-idle program loaded (`..\..\Software\roboBasic\Safe-Idle.bas`) it should stay limp. Check Controller
Information in roboBASIC, then carry on with step 18 (zero points).

**8. Update the low-battery warning in your programs.** The factory template and the owner's
programs check the battery in `robot_voltage`, where the voltage is `10 × AD(6) / 256`:

```basic
IF A < 148 THEN    ' 5.8 V, set for NiMH
```

For a 2S LiFePO4, warn at about **6.2 V** instead (3.1 V per cell): `6.2 × 25.6 = 159`

```basic
IF A < 159 THEN    ' 6.2 V, 2S LiFePO4
```

Stop using the robot soon after the warning starts; below 6.0 V the pack is empty.

**In `Programs\current\Owner-Safe-Start.bas`** this is one setting: change `BattType = 0` to
`BattType = 1` near the top. That switches the low-battery warning to 6.2 V and the fuel
gauge (key G) to a LiFePO4 voltage table.

## Bench and battery harness (with live stats)

One set of leads that runs the robot from your **bench power supply now**, and from the
**LiFePO4 pack later**, with live readings of voltage, current and charge used. Everything
uses **one plug type, XT30**, so the parts swap freely, and the readings stay valid when you
change battery.

![Harness overview](images/1-harness-overview.svg)

**The rule for plug genders:** anything that **supplies** power (the bench lead, the battery)
ends in an **XT30 female**; anything that **takes** power ends in an **XT30 male**.

### Parts and links (checked 2026-11-10/11)

| # | Part | Qty | Price | Link | For |
|---|---|---|---|---|---|
| 1 | **GT Power 180A watt meter**: volts, amps, watts, mAh used, peak amps, lowest volts | 1 | £30.39 | [Wheelspin](https://wheelspinmodels.co.uk/i/gt-power-180a-watt-meter-309075/) | Bench testing (lead 3) |
| 2 | **XT30 connector set**, 2 pairs, with heat-shrink | 2 | £2.84 each | [Wheelspin](https://wheelspinmodels.co.uk/i/xt30-connector-set-whs-2-pairs-295904/) | All leads |
| 3 | XT30 female (battery end), 5 pcs | optional | £2.99 | [Wheelspin](https://wheelspinmodels.co.uk/i/radient-xt30-female-battery-end-including-320747/) | Spares; re-terminating packs |
| 4 | **4 mm gold banana plugs**, 2 pairs | 1 | £2.14 | [Wheelspin](https://wheelspinmodels.co.uk/i/banana-plugs-4mm-gold-2prs-85045/) | Bench lead (lead 2) |
| 5 | **18 AWG silicone wire**, 1 m red + 1 m black | 1 | £2.38 | [Wheelspin](https://wheelspinmodels.co.uk/i/silicone-wire-18awg-1m-black1m-red-150-strands-279130/) | All leads |
| 6 | Heat-shrink assortment, 1–10 mm | 1 | £9.49 | [Wheelspin](https://wheelspinmodels.co.uk/i/heat-shrink-tube-pack-123456810mm-360057/) | All joints |
| 7 | **2,200 µF 16 V low-ESR capacitor**: genuine **Panasonic FM** | 1 | £3.26, free delivery | [eBay: connector-shack (Bridlington)](https://www.ebay.co.uk/itm/125242633522) (choose quantity 1). Alternative: [RS 708-3661](https://uk.rs-online.com/web/p/aluminium-capacitors/7083661) (Panasonic FR, pack of 5, £4.45 + VAT) | Robot lead (lead 4) |
| 8 | **Robot plug**, 2-pin, matching the board's battery socket | 1 | £0–5 | see below | Robot lead |
| 9 | **Waterproof inline mini-blade fuse holder, with 10 A fuse**, 18 AWG | 1 | £6.31, free delivery | [eBay: Edinburgh seller](https://www.ebay.co.uk/itm/800803365225): choose **Mini**, **18 AWG** and **10A**. Cheaper: [5 holders, 20 A fuses (switch_elec)](https://www.ebay.co.uk/itm/252160318702) £4.49 + [5 × 10 A fuses](https://www.ebay.co.uk/itm/124502091324) £1.69 | Robot lead |
| 10 | **0.28" dual voltmeter/ammeter**, 0–100 V / 0–10 A, built-in shunt, runs on 4.5–30 V | 1 | £4.95, free delivery | [eBay: dolphin114 (London)](https://www.ebay.co.uk/itm/154690708868). Alternative: [0.28" red/blue (Basildon)](https://www.ebay.co.uk/itm/318393108452) £7.42. Wiring reference: [ProtoSupplies](https://protosupplies.com/product/dual-display-0-100v-0-10a-panel-meter/) | **On-robot volts and amps** (lead 5): 5 wires; not bought |
| 10a | **Smaller alternative to item 10: 0.5" OLED voltmeter**, 2-wire, 15 × 18 × 3.2 mm, **volts only** | 1 | £4.37–5.25 | [eBay: Rotherham seller](https://www.ebay.co.uk/itm/267788976177) £4.37 or [Cardiff seller](https://www.ebay.co.uk/itm/257789370984) £5.25. Size from [PMD Way's spec](https://pmdway.com/products/tiny-0-5-inch-oled-digital-voltmeter) | **On-robot display** (lead 6) |
| 13b | Volts-only, LED: 0.28" 2-wire voltmeter, 2.5–30 V, about 23 × 15 × 10 mm | 1 | £3.89 | [eBay: Milton Keynes seller](https://www.ebay.co.uk/itm/303307756026) | **This build's choice** (bought). Brighter than the OLED, bigger. Holder: `../../3D-Models/Voltmeter-Pod/`; **2 wires**, red and black: lead 6 |
| — | **Or, instead of item 7:** Futaba receiver capacitor 1800 µF | — | £6.18 | [Wheelspin](https://wheelspinmodels.co.uk/i/futaba-receiver-capacitor-1800uf-360395/) | **This build's choice:** plug cut off and soldered into the robot lead (lead 4). Or plug it into a spare servo socket: no soldering, but it uses a channel. Rated **16 V** (its leaflet: see below). |

**You need only ONE capacitor**, either item 7 **or** the Futaba plug-in. Both do the same
job: they hold extra charge right where the servos draw it, so a sudden burst doesn't dip the
voltage enough to reset the controller.
- **Either goes in the robot lead.** This build uses the **Futaba one** (bought 2026-11-13),
  with its 3-wire servo plug **cut off** and its wires soldered into the lead (lead 4). That
  keeps every spare servo channel free for add-ons (only 11 and 17 are left unplanned on this
  robot). Plugged into a spare servo socket instead, it does the same job without soldering,
  but uses up a channel.
- **Item 7** is the cheaper choice if you're buying, and it's low-ESR.
- **The Futaba one's leaflet** (RX Capacitor, 1M23N21103, 2021), photographed 2026-12-01:
  `../../Third-Party/Addons/Battery-LiFePO4/Futaba-RX-Capacitor-leaflet-paper.jpg`. The capacitor
  is rated **16 V**; Futaba says to use it on **4.8 V or 7.4 V** receiver supplies, which the 2S
  LiFePO4 pack (7.3 V full) is within. Its warnings: **never connect it in reverse**, no
  overvoltage, don't take it apart (it holds a little acid), and Futaba says it's **for receivers
  only**, so this build's use across the robot lead is outside what Futaba intended.
- Fitting both does no harm, but adds nothing worth having.

Only the battery packs, watt meter, plugs, wire and heat-shrink come from Wheelspin. The
capacitor, fuse holder, robot plug and on-robot meter are on eBay UK, all from UK sellers.

About **£55–70** in total.

**The robot plug (item 8), cheapest first:**
1. **Reuse the old NiMH pack's plug** (free): it already fits the robot. Cut it off with
   5 cm of wire, and note which wire is + before you cut (step 2).
2. **Ready-made pigtail** (once you've confirmed the socket is JST VH, with 3.96 mm pin
   spacing):
   - [eBay: komodo-electro (Brighton)](https://www.ebay.co.uk/itm/236845676040), £4.90: choose
     **Single Ended** and **2** pins
   - or [eBay: lucasuk777 (Manchester)](https://www.ebay.co.uk/itm/406295113383), £6.64:
     **2 Pin**

   Both are 20 cm leads. Their wire gauge isn't stated and is probably thinner than 18 AWG,
   so cut them short (5 cm) and join them to 18 AWG. Reusing the old pack's plug avoids
   this.
3. **Crimp your own:** JST **VHR-2N** housing,
   [Ace On Group (£0.90)](https://shop.aceongroup.com/products/jst-vhr-2n-crimp-housing-2way-3-96mm)
   or [RS 820-1172](https://uk.rs-online.com/web/p/wire-housings-plugs/8201172), plus SVH
   crimp terminals and a crimp tool. Only worth it if you need several.

### Lead 2: the bench lead (PSU → XT30 female)

![Bench lead wiring](images/2-bench-lead.svg)

30 cm of red and black 18 AWG, with a banana plug on one end of each and an **XT30 female** on
the other. Solder red to the XT30's **+** pin and black to **−** (both marked on the housing),
then heat-shrink.

### Lead 3: the watt meter (XT30 male in, XT30 female out)

![Watt meter wiring](images/3-watt-meter.svg)

The GT Power meter comes with Deans plugs. Replace them:
- **XT30 male** on the **SOURCE** lead
- **XT30 female** on the **LOAD** lead

It powers itself from the source side, which works at 6–7 V.

### Lead 4: the robot lead (XT30 male → fuse → capacitor → robot plug)

![Robot lead wiring](images/4-robot-lead.svg)

Keep it short (10–15 cm).
1. **Fuse:** put the **10 A fuse in the red (+) wire**.
2. **Capacitor (stops brown-out resets):** when several servos start at once they pull a
   sharp burst of current, and the voltage dips for a few milliseconds. The capacitor
   supplies that burst, so the MR-C3024 doesn't reset (the likely cause of the step-18
   failure). Fit it across red and black **right next to the robot plug**:
   - **Check the voltage printed on it** is at least **8.4 V**. If it isn't marked, use item 7
     (2,200 µF 16 V) instead.
   - **Futaba capacitor:** cut the servo plug off, leaving the wires as long as you can. Its
     **red** wire goes to the lead's **red (+)**, its **black or brown** to the lead's
     **black (−)**. The third wire (white or yellow, signal) isn't used: cut it short and
     heat-shrink its end.
   - **Item 7 (bare capacitor):** long leg (+) to red, **striped side (−) to black**.
   - Splice each wire in: strip a short gap in the lead's wire (or join at the plug's
     terminals), wrap and solder, then heat-shrink. Tape or heat-shrink the capacitor's body
     to the lead so its wires don't flex.

   **Fitted the wrong way round, it can burst.** Check with the multimeter before the first
   power-up.
3. **Check:** heat-shrink everything, then check polarity at the robot plug with the
   multimeter against what you measured on the old pack.

A small spark the first time you plug in a charged pack is normal: it's the capacitor
charging.

### Lead 5 (optional, not this build's): volts and amps on the robot

![On-robot meter wiring](images/5-on-robot-meter.svg)

**This build's meter is the 2-wire voltmeter (item 13b): wire it as lead 6, not this.** Lead 5
is only for item 10, which has five wires because it measures amps too.

The watt meter (82 g, 85 × 42 × 25 mm) is a bench tool. For **live volts and amps on the robot
all the time**, build the 0.28" volt/amp meter (item 10) into the robot lead:
- **Size and draw:** 48 × 29 × 22 mm, about 10–15 g, under 20 mA.
- **Where:** stick it to the back cover where you can see it.
- **What it shows:** **volts** (red) and **amps** (blue), live, while the robot moves. It
  doesn't count mAh: that needs the watt meter, or the INA226 on the ESP32 upgrade.

**Wiring:** it measures current on the **negative** wire.
- **Thick black** to the source −, **thick red** to the robot's −.
- **Thin red** (meter power) and **thin yellow** (voltage sense) to + after the fuse.
- **Thin black** can stay unconnected.

**Never put the thick wires in the + line or swap them: that destroys the meter.** Colours
vary between sellers, so follow the diagram that comes with yours if it differs.

### Lead 6 (this build's): a 2-wire volts-only display

![2-wire voltmeter wiring](images/6-tiny-voltmeter.svg)

**This build's meter** (item 13b, the 0.28" LED voltmeter, 2.5–30 V) has just **two wires**:
**red to + after the fuse, black to −**. The 0.5" OLED (item 10a) wires the same way.

**No smaller meter shows amps:** every volt/amp display found (eBay UK, November 2026) is the
48 × 29 mm size, because measuring current needs a shunt and its own circuitry. If **volts**
are enough on the robot, the **0.5" OLED voltmeter** (item 10a) is about as small as it gets:
- **Size:** 15 × 18 × 3.2 mm, about 2 g. It fits on the back cover or the shoulder.
- **Wiring:** just **two wires**: red to + (after the fuse), black to −. It runs from the
  voltage it measures (3.5–30 V), which covers the NiMH and LiFePO4 ranges.
- **What it shows:** battery volts, live. With the voltage tables in the fuel-gauge section
  of `Software\roboBasic\README.md`, volts tell you the charge left.
- **Storage:** it draws a few mA whenever it's connected, so unplug the pack when the robot
  is stored.

**For amps,** use the watt meter on the bench. Live amps on the robot means either the
48 × 29 mm meter (lead 5) or the INA226 current sensor of the ESP32 upgrade, which shows
everything on the robot's own LCD.

### Lead 7 (bench tool): the servo tester lead (XT30 male → servo plug)

![Servo tester lead wiring](images/7-servo-tester-lead.svg)

Runs the **eTronix SerCon servo tester** (ET0050) from the bench supply, through the bench lead
(lead 2), with the watt meter (lead 3) in between if you want each servo's current.

**What's known about the tester (checked 2026-11-25):** the
[Wheelspin listing](https://wheelspinmodels.co.uk/i/etronix-sercon-servo-and-controller-tester-62618/),
the [UK distributor's page](https://cmldistribution.co.uk/product/ET0050/etronix-servo-tester-with-aluminium-case)
and [Arrow Models](https://www.arrowmodels.com/etronix-servo-tester-with-aluminium-case) give
manual, neutral and "window wiper" modes and 1–3 servos or ESCs, but **no input voltage, pulse
range or input connector**. Wheelspin suggests a receiver pack, which means 4.8–6 V. Testers of
this design take power through a **3-pin servo plug on their input pins** (the end apart from
the three outputs) and pass it straight on to the servos. Until the label or leaflet says
otherwise, treat **6.0 V as the most**. That also suits the RoboNova's HSR-8498HB servos
(rated 6.0–7.4 V).

**Parts:** one servo extension lead (any JR/Futaba-style lead, 22–26 AWG is fine for up to
three servos), the second XT30 male from the connector set (item 2), heat-shrink.

1. **Cut the extension lead** about 20 cm from its **female** end (the end with sockets, which
   pushes onto the tester's pins). Keep that half.
2. **Red** (the middle wire) to the XT30 male's **+** pin; **brown or black** to **−**.
   Solder, heat-shrink each pin.
3. **The signal wire** (orange, yellow or white) isn't used: cut it short and heat-shrink its
   end so it can't touch anything.
4. **Check with the multimeter** before first use: + on the plug's middle socket, − on the
   brown/black one, no short between them.

**Using it:**
- Supply set **before** connecting: **5.0 V** for the first power-up, then **6.0 V**; current
  limit about **1.5 A** for one servo, **3 A** for three (an HSR-8498HB stalls at 1.2 A at 6 V).
- Push the plug onto the tester's **input** pins with brown/black on the **−** mark (look for
  `−`, `GND` or a printed polarity beside the pins). The servo plugs go on the output pins the
  same way round.
- **A servo in the robot moves the robot:** in window-wiper mode it swings to its full
  angles, which can drive a joint into its stop. Test a fitted servo with the knob in manual
  mode, starting from neutral, or take the servo out first. Don't plug the tester into the
  MR-C3024's sockets: it would be a second power source on the robot's bus (hazard P5).

### Using it

1. **Unplug the robot's battery.** Never connect the supply and a battery at the same time,
   and leave the charging jack empty.
2. Set the supply **before** connecting:
   - **7.0 V** (like a fresh pack), or **6.6 V** to imitate a LiFePO4 mid-charge
   - the **current limit to its maximum**
3. Supply output off. Connect: bench lead → watt meter → robot lead.
4. Robot **on its back on a towel**. Supply output on, then the robot's switch.
5. Read the meter and write down the **peak amps** and **lowest volts** for each of:
   - **idle** (servos off)
   - **standing** (servos holding)
   - **gentle moves** (bow, hands up)
   - then, standing on the table, **walking**

**What the numbers tell you:**
- **Peak amps** sets the battery rating you need. A 2,200 mAh 20C pack (44 A) has plenty of
  margin over 10–15 A.
- **If the supply's current limit is lower than the peaks** (many bench supplies give 3–5 A),
  the supply itself sags, like a weak battery. You'll see the volts drop as the current hits
  the limit. Use the supply for setup, zero points and gentle moves, and the battery for
  walking.
- **Lowest volts below about 5.8 V** during a move means resets are likely.
- **mAh used** over a few minutes of typical use gives the run time for any pack size.

**When you change to the LiFePO4 pack:**
- **Re-terminate the pack** with an **XT30 female** (the Spektrum comes with EC3, the Radient
  with a Futaba plug). It then plugs into the watt meter or straight into the robot lead.
  Nothing else changes.
- **The readings carry over:** peak amps, mAh per session and lowest volts all still apply.
- **Set `BattType = 1`** in `Programs\current\Owner-Safe-Start.bas`, so the robot's own LCD
  fuel gauge and low-battery warning use LiFePO4 voltages. Compare its reading with the
  meter's once to check they agree.

## Looking after it

- **Charge** only on a LiFePO4 charger, off the robot, ideally with the balance lead.
- **Never run it below 6.0 V** (3.0 V per cell). Over-discharging damages LiFePO4.
- **Storage:** about half charge (about 6.6 V), somewhere cool.
- Check the pack and adapter for damage or swelling now and then.

## Not confirmed

- **The battery socket type.** From the board photo (`..\..\Media\3925.jpg`) it's a white,
  shrouded 2-pin header with a locking ramp, most likely JST VH, but neither the manual nor an
  online search confirms it. Step 2 settles it.
- **The controller's own voltage limit.** The 2008 pinout says 4.5-6.0 V; another note in this
  project says 6-8 V. The stock NiMH already reaches about 7.2 V when fresh, so a 2S LiFePO4
  (7.2 V full) stays within what the board has always seen.
