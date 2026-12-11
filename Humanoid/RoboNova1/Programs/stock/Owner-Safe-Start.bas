' Owner-Safe-Start.bas: the maintainer's own 2009 "Full - with remote" program with a safer,
' self-testing start-up and later additions (2026). See Software\roboBasic\README.md.
' GENERATED: this file = Owner-Safe-Start.template.bas + the library moves it uses
' (Simulation/moves/gen_bas.py --into; the --only list is in
' Owner-Safe-Start.template.moves.txt). Edit the template, then regenerate.
' Move routines call the library (GOSUB mv_...) where that loses nothing; see
' Owner-Safe-Start.switch-report.txt for the ones kept as written, and why.
' Credits: built on Hitec RCD's RoboNova-1 template program and its motion routines
' (CD1, 2005). The exercise routines (push-ups, crunches, leg lifts...) come from
' Matt Bauer's "Motion Routines - DEMO 1" (Bauer Independents, for Hitec/Multiplex Europe).
'================================================
' templet program 
'
'GA0, 		GA1, 		GA2, 		GA3, 		GA4, 		GA5, 	GA6 = all
'left foot,	left ankle,	left knee	left thigh	left waist
'GB0, 			GB1, 		GB2, 		GB3, 		GB4, 		GB5, 	GB6 = all
'left sholder	left elbow	left wrist
'GC0, 			GC1, 		GC2, 		GC3, 		GC4, 		GC5, 	GC6 = all
'right sholder	right elbow	right wrist
'GD0, 			GD1, 			GD2, 		GD3, 		GD4, 		GD5, 	GD6 = all
'right foot,	right ankle,	right knee	right thigh	right waist

' RR : internal parameter variable / ROBOREMOCON / Action command
' A  : temporary variable          / REMOCON
' A16,A26 : temporary variable 
'
'== auto_main ===================================
GOTO AUTO
FILL 255,10000

DIM RR AS BYTE
DIM A AS BYTE
DIM TiltValue AS BYTE
DIM A16 AS BYTE
DIM A26 AS BYTE
DIM count AS BYTE
DIM SonarTest AS BYTE
DIM DartLoaded AS BYTE
DIM LCDTest AS BYTE

CONST ID = 0     ' 1:0, 2:32, 3:64, 4:96,

'== Action command check (50 - 82)
IF RR > 50 AND RR < 83 THEN GOTO action_proc 

RR = 0
SonarTest = 0
DartLoaded = 0
LCDTest = 0

PTP SETON 				
PTP ALLON				

'== motor diretion setting ======================
DIR G6A,1,0,0,1,0,0		
DIR G6B,1,1,1,1,1,1		
DIR G6C,0,0,0,0,0,0		
DIR G6D,0,1,1,0,1,0		


'== SAFE START-UP WITH SELF-TEST (added 2026-11-09) =======================
' Replaces the owner's start-up, which switched every servo on without
' reading where they were. Each step is shown on the LCD and plays a note.
' The servos stay OFF until every sensor check passes, or until you choose
' to carry on anyway with key 0 on the IR remote.
' Hold the robot upright during the checks: with the servos off it can't
' stand by itself. After the checks there is a 5-second countdown, then it
' reads its servo positions, switches them on and stands up slowly.
' The dart launcher's trigger (ch 16) stays switched off until you first press
' 1 or 3, so it can't fire during start-up.

DIM failCount AS BYTE
DIM adPort AS BYTE
DIM limLo AS BYTE
DIM limHi AS BYTE
DIM a1 AS BYTE
DIM a2 AS BYTE
DIM diff AS BYTE
DIM n AS BYTE
DIM DartPowered AS BYTE
DartPowered = 0

DIM DartFitted AS BYTE
DartFitted = 1		' 1 = dart launcher fitted to the right hand, 0 = not fitted.
			' Change it here, or at any time with IR key E / gamepad D.
			' When 0: keys 1 and 3 do the factory bow and sit, and the dart's
			' trigger servo (ch 16) is never switched on.

DIM AllowTumbles AS BYTE	' worked out from TumbleMode and DartFitted (set_tumbles)
DIM TumbleMode AS BYTE
TumbleMode = 1		' Handstand and tumbles throw the robot onto its arms:
			'   0 = never allowed
			'   1 = allowed only while the dart is set as NOT fitted (default)
			'   2 = always allowed (risks the dart)
			' While locked: key 9 = bow, 2nd-row up = hands up,
			' 2nd-row down = sit (the factory moves that keys 1-3 used to do),
			' 2nd-row left = sensor display on, right = off.
AllowTumbles = 0

' Sonar walking (key 2)
DIM distanceMain AS BYTE		' chest sonar AD3 (the smaller of two readings)
DIM distanceOffset AS BYTE		' side/offset distance sensor AD1
DIM Blocked AS BYTE			' 0 = clear, 1 = blocked, 2 = sonar fault
DIM BoxedCount AS BYTE			' times in a row it found no way out
DIM SideNear AS BYTE
SideNear = 0		' 0 = don't use AD1. To use it, watch AD1 on the sensor display
			' (2nd-row left) with your hand at about 15 cm from the sensor,
			' and put that reading here. Readings at or above it count as
			' blocked (Sharp-type sensors read HIGHER when something is closer;
			' if yours reads lower when closer, leave this at 0).
distanceMain = 0
distanceOffset = 0
BoxedCount = 0
CONST SONAR_STOP = 10		' AD3 below this = blocked. About 2 inches per count, so ~50 cm
CONST TURNS_ROUND = 2		' extra left turns when boxed in (owner's value)
CONST BOXED_MAX = 3		' give up sonar walking after this many boxed-in turns in a row

' Fall detection
DIM Fallen AS BYTE			' 0 = upright, 1 = down, 2 = gave up getting up
DIM GetUpTries AS BYTE
Fallen = 0
GetUpTries = 0
CONST GETUP_MAX = 2		' get-up attempts before switching the servos off

' Sensor display (2nd-row left / right)
DIM SensorShow AS BYTE
DIM SensorIdx AS BYTE
DIM ShowCount AS BYTE
DIM vt AS INTEGER
DIM vw AS INTEGER
DIM vf AS INTEGER
SensorShow = 0
SensorIdx = 0
ShowCount = 0
CONST SHOW_PASSES = 15		' main-loop passes per sensor (about 1.5-2 s)

CONST BATT_MIN = 148		' 5.8 V (volts = 10 x value / 256): NiMH low-battery level.
				' For a 2S LiFePO4 set BattType = 1 below instead (warns at 6.2 V)
CONST BATT_MAX = 192		' 7.5 V
CONST TILT_MIN = 30		' below this the robot is lying on its front (owner's value)
CONST TILT_MAX = 180		' above this it is lying on its back (owner's value)
CONST DIST_MIN = 3		' distance sensors: 0 or 255 usually means unplugged or faulty
CONST DIST_MAX = 253
CONST LIGHT_MIN = 1
CONST LIGHT_MAX = 254
CONST WOBBLE_MAX = 25		' two readings 0.1 s apart may differ by this much
' These limits are first guesses: the screen shows every reading, so adjust
' them once you've seen what your sensors normally read.

' Bluetooth gamepad (#136067): read between moves, alongside the IR remote
DIM BtKey AS BYTE
DIM BtOn AS BYTE
BtOn = 1		' 0 = ignore the Bluetooth serial port

' Fuel gauge (key G, the start-up, and the sensor display's battery screen)
DIM BattType AS BYTE
BattType = 0		' 0 = stock 5-cell NiMH, 1 = 2S LiFePO4 (Addons\Battery-LiFePO4)
DIM BattLow AS BYTE	' low-battery warning level (AD6 value)
DIM BattPct AS BYTE	' rough charge left, %
DIM BattRaw AS BYTE	' averaged AD6 reading
IF BattType = 1 THEN
	BattLow = 159		' 6.2 V = 3.1 V per cell
ELSE
	BattLow = BATT_MIN	' 5.8 V
ENDIF

TEMPO 230
LCDINIT
PRINT &HFE,&H01
PRINT "RoboNova start"
PRINT &HFE,&HC0
PRINT "Self-test..."
MUSIC "C"
DELAY 1500

self_test:
failCount = 0

PRINT &HFE,&H01
PRINT "1 Battery AD6"
MUSIC "D"
adPort = 6
limLo = BattLow
limHi = BATT_MAX
GOSUB check_ad

PRINT &HFE,&H01
PRINT "2 Tilt AD0"
MUSIC "E"
adPort = 0
limLo = TILT_MIN
limHi = TILT_MAX
GOSUB check_ad

PRINT &HFE,&H01
PRINT "3 Sonar AD3"
MUSIC "F"
adPort = 3
limLo = DIST_MIN
limHi = DIST_MAX
GOSUB check_ad

PRINT &HFE,&H01
PRINT "4 Distance AD1"
MUSIC "G"
adPort = 1
limLo = DIST_MIN
limHi = DIST_MAX
GOSUB check_ad

PRINT &HFE,&H01
PRINT "5 Light AD2"
MUSIC "A"
adPort = 2
limLo = LIGHT_MIN
limHi = LIGHT_MAX
GOSUB check_ad

' AD4 and AD5: not known what (if anything) is plugged in, so just show them
PRINT &HFE,&H01
PRINT "6 AD4 / AD5"
MUSIC "B"
a1 = AD(4)
a2 = AD(5)
PRINT &HFE,&HC0
PRINT FORMAT(a1,DEC)
PRINT " / "
PRINT FORMAT(a2,DEC)
DELAY 2000

IF failCount > 0 THEN GOTO test_failed
GOTO test_passed

'-------------------------------------------------
' Read sensor adPort twice and check it's between limLo and limHi and steady.
check_ad:
	a1 = AD(adPort)
	DELAY 100
	a2 = AD(adPort)
	IF a1 > a2 THEN
		diff = a1 - a2
	ELSE
		diff = a2 - a1
	ENDIF
	PRINT &HFE,&HC0
	PRINT FORMAT(a2,DEC)
	IF a2 < limLo THEN
		PRINT " LOW - FAIL"
		failCount = failCount + 1
		MUSIC "CC"
	ELSEIF a2 > limHi THEN
		PRINT " HIGH - FAIL"
		failCount = failCount + 1
		MUSIC "CC"
	ELSEIF diff > WOBBLE_MAX THEN
		PRINT " JUMPY - FAIL"
		failCount = failCount + 1
		MUSIC "CC"
	ELSE
		PRINT " OK"
	ENDIF
	DELAY 1500
	RETURN

'-------------------------------------------------
test_failed:
PRINT &HFE,&H01
PRINT "SELF-TEST FAILED"
PRINT &HFE,&HC0
PRINT FORMAT(failCount,DEC)
PRINT " problem(s)"
MUSIC "GEC"
DELAY 3000
PRINT &HFE,&H01
PRINT "1=retry 0=go on"
PRINT &HFE,&HC0
PRINT "Servos are OFF"
failed_wait:
	A = REMOCON(1)
	A = A - ID
	IF A = 1 THEN GOTO self_test		' key 1: run the checks again
	IF A = 10 THEN GOTO test_passed		' key 0: start anyway
	DELAY 100
	GOTO failed_wait

'-------------------------------------------------
test_passed:
GOSUB batt_show				' fuel gauge before the servos start
DELAY 2500
GOSUB dart_status			' and whether the dart is set as fitted
DELAY 2000
PRINT &HFE,&H01
PRINT "Self-test done"
PRINT &HFE,&HC0
PRINT "Hold me upright"
MUSIC "CEG"
DELAY 1500
FOR n = 1 TO 5
	PRINT &HFE,&HC0
	PRINT "Starting in "
	a1 = 6 - n
	PRINT FORMAT(a1,DEC)
	PRINT "s "
	MUSIC "C"
	DELAY 1000
NEXT n

PRINT &HFE,&H01
PRINT "7 Reading servos"
MUSIC "D"
' 1 = read the servo's position and hold it. Ch 16 (dart trigger, a Futaba
' servo that can't report its position) is 0 and stays switched off below.
GETMOTORSET G24,1,1,1,1,1,0,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,1,0
DELAY 500

PRINT &HFE,&H01
PRINT "8 Servos on"
MUSIC "E"
SPEED 5
MOTOR G6A
MOTOR G6B
MOTOR G6D
MOTOR 12
MOTOR 13
MOTOR 14
MOTOR 15
DELAY 500

PRINT &HFE,&H01
PRINT "9 Standing up"
MUSIC "F"
GOSUB standard_pose

PRINT &HFE,&H01
PRINT "I've come to"
PRINT &HFE,&HC0
PRINT "drink ur brains."
MUSIC "CDE"
'================================================


'================================================
MAIN:
GOSUB robot_voltage			' enabled again (fixed below)
GOSUB robot_tilt			' gets up if it has fallen
IF Fallen = 2 THEN GOTO cant_get_up	' get-up failed GETUP_MAX times

IF SensorShow > 0 THEN			' 2nd-row left/right
	GOSUB show_sensor
ENDIF
IF SonarTest > 0 THEN			' key 2
	GOSUB sonar_step
ENDIF

'-----------------------------
IF RR = 0 THEN GOTO MAIN1

ON RR GOTO MAIN,K1,K2,K3,K4,K5,K6,K7,K8,K9,K10,K11,K12,K13,K14,K15,K16,K17,K18,K19,K20,K21,K22,K23,K24,K25,K26,K27,K28,K29,K30,K31,K32
GOTO main_exit

'-----------------------------
'Bluetooth gamepad (Hitec/Multiplex #136067, through the Bluetooth module on ERX/ETX)
MAIN1:
IF BtOn = 0 THEN GOTO ir_check
ERX 4800, BtKey, ir_check		' nothing from the gamepad: go on to the IR remote
IF BtKey = 69 THEN GOTO k11		' Up:    walk forward
IF BtKey = 66 THEN GOTO k12		' Down:  walk backward
IF BtKey = 68 THEN GOTO k14		' Left:  step left
IF BtKey = 67 THEN GOTO k13		' Right: step right
IF BtKey = 71 THEN GOTO k22		' L:     turn left
IF BtKey = 70 THEN GOTO k24		' R:     turn right
IF BtKey = 73 THEN GOTO k1		' A:     fire the dart if loaded (bow if no dart)
IF BtKey = 74 THEN GOTO k3		' B:     load / unload a dart (sit if no dart)
IF BtKey = 72 THEN GOTO k2		' C:     sonar walking on/off
IF BtKey = 65 THEN GOTO k18		' D:     dart fitted / not fitted
IF BtKey = 75 THEN GOTO k16		' Start: sit + servos off / stand up
'REMOCON Remote
ir_check:
A = REMOCON(1)
A = A - ID	
ON A GOTO MAIN,K1,K2,K3,K4,K5,K6,K7,K8,K9,K10,K11,K12,K13,K14,K15,K16,K17,K18,K19,K20,K21,K22,K23,K24,K25,K26,K27,K28,K29,K30,K31,K32
GOTO MAIN
'-------------------------------------------------
action_proc:
A = RR - 50
ON A GOTO MAIN,K1,K2,K3,K4,K5,K6,K7,K8,K9,K10,K11,K12,K13,K14,K15,K16,K17,K18,K19,K20,K21,K22,K23,K24,K25,K26,K27,K28,K29,K30,K31,K32
RETURN
'-----------------------------
main_exit:
	IF RR > 50 THEN RETURN
	RR = 0
	GOTO MAIN











'================================================
' DEFINE KEY LOGIC
' Every key shows its move on the LCD and plays a short note (key_note)
' before it moves, so you can see the remote is working.
k1:					' 1: aim and fire the dart launcher (bow if no dart)
	IF DartFitted = 0 THEN			' factory key 1 move
		PRINT &HFE,&H01
		PRINT "Bow"
		GOSUB key_note
		GOSUB bow_pose
		GOSUB standard_pose
		GOTO main_exit
	ENDIF
	IF DartLoaded > 0 THEN
		PRINT &HFE,&H01
		PRINT "Fire!"
		GOSUB key_note
		GOSUB dart_aim
	ELSE
		' Firing an unloaded dart would flip the catch to "loaded", so don't
		PRINT &HFE,&H01
		PRINT "Dart not loaded"
		PRINT &HFE,&HC0
		PRINT "3 = load"
		MUSIC "C"
	ENDIF
	GOTO main_exit

'rapid_cong rapid_armout rapid_armfwd

k2:					' 2: sonar walking on/off
	IF SonarTest > 0 THEN
		SonarTest = 0
		PRINT &HFE,&H01
		PRINT "Sonar walk off"
	ELSE
		SonarTest = 1
		BoxedCount = 0
		PRINT &HFE,&H01
		PRINT "Sonar walk on"
	ENDIF
	GOSUB key_note
	GOTO main_exit
k3:					' 3: load / unload a dart (sit if no dart)
	IF DartFitted = 0 THEN			' factory key 3 move
		PRINT &HFE,&H01
		PRINT "Sit down"
		GOSUB key_note
		GOSUB sit_down_pose
		DELAY 1000
		GOSUB standard_pose
		GOTO main_exit
	ENDIF
	PRINT &HFE,&H01
	IF DartLoaded > 0 THEN
		PRINT "Dart: unload"
	ELSE
		PRINT "Dart: load"
	ENDIF
	GOSUB key_note
	GOSUB dart_load
	DELAY 1000
	GOSUB standard_pose
	GOTO main_exit
k4:
	PRINT &HFE,&H01
	PRINT "Sit, hands up"
	GOSUB key_note
	GOSUB sit_hans_up
	DELAY 1000
	GOSUB standard_pose
	GOTO main_exit
k5:
	PRINT &HFE,&H01
	PRINT "Foot up"
	GOSUB key_note
	GOSUB foot_up
	GOSUB standard_pose
	GOTO main_exit
k6:
	PRINT &HFE,&H01
	PRINT "Body move"
	GOSUB key_note
	GOSUB body_move
	GOSUB standard_pose
	GOTO main_exit
k7:
	PRINT &HFE,&H01
	PRINT "Flap arms"
	GOSUB key_note
	GOSUB wing_move
	GOSUB standard_pose
	GOTO main_exit
k8:
	PRINT &HFE,&H01
	PRINT "Punch R then L"
	GOSUB key_note
	GOSUB right_shoot
	GOSUB standard_pose
	DELAY 500
	GOSUB left_shoot
	GOSUB standard_pose
	DELAY 500
	GOTO main_exit
k9:
	IF AllowTumbles = 1 THEN
		PRINT &HFE,&H01
		PRINT "Handstand"
		GOSUB key_note
		SPEED 8
		GOSUB handstanding
		DELAY 1000
		SPEED 6
		GOSUB standard_pose
	ELSE
		' Factory key 1 move, displaced by the dart
		PRINT &HFE,&H01
		PRINT "Bow"
		GOSUB key_note
		GOSUB bow_pose
		GOSUB standard_pose
	ENDIF
	GOTO main_exit
k10:
	PRINT &HFE,&H01
	PRINT "Fast walk"
	GOSUB key_note
	GOSUB fast_walk
	GOSUB standard_pose
	GOTO main_exit
k11:					' ^ 1
	PRINT &HFE,&H01
	PRINT "Walk forward"
	GOSUB key_note
	GOSUB forward_walk
	GOSUB standard_pose
	GOTO main_exit
k12:					' _ 1
	PRINT &HFE,&H01
	PRINT "Walk backward"
	GOSUB key_note
	GOSUB backward_walk
	GOSUB standard_pose
	GOTO main_exit
k13:					' > 1
	PRINT &HFE,&H01
	PRINT "Step right"
	GOSUB key_note
	SPEED 8
	GOSUB right_shift
	SPEED 6
	GOSUB standard_pose
	GOTO main_exit
k14:					' < 1
	PRINT &HFE,&H01
	PRINT "Step left"
	GOSUB key_note
	SPEED 8
	GOSUB left_shift
	SPEED 6
	GOSUB standard_pose
	GOTO main_exit
k15:					' A
	PRINT &HFE,&H01
	PRINT "Left attack"
	GOSUB key_note
	GOSUB left_attack
	GOSUB standard_pose
	GOTO main_exit
k16:					' Power (sit + motors off / stand)
	PRINT &HFE,&H01
	PRINT "Sit / stand"
	GOSUB key_note
	GOSUB sit_down_pose16
	GOTO main_exit

k17:					' C
	PRINT &HFE,&H01
	PRINT "Step fwd-left"
	GOSUB key_note
	GOSUB left_forward
	GOSUB standard_pose
	GOTO main_exit
k18:					' E: dart fitted / not fitted (was "play note C")
	GOSUB key_note
	IF DartFitted = 1 THEN
		IF DartLoaded > 0 THEN		' don't let go of a cocked catch
			PRINT &HFE,&H01
			PRINT "Unload dart 1st"
			PRINT &HFE,&HC0
			PRINT "(key 3)"
			MUSIC "C"
			DELAY 2000
			GOTO main_exit
		ENDIF
		DartFitted = 0
		IF DartPowered = 1 THEN
			MOTOROFF 16			' trigger servo off
			DartPowered = 0
		ENDIF
	ELSE
		DartFitted = 1
	ENDIF
	GOSUB dart_status
	DELAY 2000
	GOTO main_exit
'------------------------------------------------
dart_status:					' work out AllowTumbles, then show the setting
	IF TumbleMode = 2 THEN
		AllowTumbles = 1
	ELSEIF TumbleMode = 1 THEN
		IF DartFitted = 0 THEN
			AllowTumbles = 1
		ELSE
			AllowTumbles = 0
		ENDIF
	ELSE
		AllowTumbles = 0
	ENDIF
	PRINT &HFE,&H01
	IF DartFitted = 1 THEN
		PRINT "Dart: fitted"
		PRINT &HFE,&HC0
		IF AllowTumbles = 1 THEN
			PRINT "Tumbles ON (!)"
		ELSE
			PRINT "1=fire 3=load"
		ENDIF
	ELSE
		PRINT "Dart: not fitted"
		PRINT &HFE,&HC0
		IF AllowTumbles = 1 THEN
			PRINT "Factory moves"	' keys 1, 3, 9 and the 2nd-row tumbles as Hitec's
		ELSE
			PRINT "1=bow 3=sit"
		ENDIF
	ENDIF
	RETURN
k19:					' P2
	PRINT &HFE,&H01
	PRINT "Get up (back)"
	GOSUB key_note
	GOSUB backward_standup
	GOSUB standard_pose
	GOTO main_exit
k20:					' B
	PRINT &HFE,&H01
	PRINT "Right attack"
	GOSUB key_note
	GOSUB right_attack
	GOSUB standard_pose
	GOTO main_exit
k21:					' ^ 2
	IF AllowTumbles = 1 THEN
		PRINT &HFE,&H01
		PRINT "Fwd tumble"
		GOSUB key_note
		GOSUB forward_tumbling
		GOSUB standard_pose
	ELSE
		' Factory key 2 move, displaced by sonar walking
		PRINT &HFE,&H01
		PRINT "Hands up"
		GOSUB key_note
		GOSUB hans_up
		DELAY 500
		GOSUB standard_pose
	ENDIF
	GOTO main_exit
k22:					' *
	PRINT &HFE,&H01
	PRINT "Turn left"
	GOSUB key_note
	GOSUB left_turn
	GOSUB standard_pose
	GOTO main_exit
k23:					' F
	PRINT &HFE,&H01
	PRINT "Note D"
	TEMPO 230
	MUSIC "D"
	GOTO main_exit
k24:					' #
	PRINT &HFE,&H01
	PRINT "Turn right"
	GOSUB key_note
	GOSUB right_turn
	GOSUB standard_pose
	GOTO main_exit
k25:					' P1
	PRINT &HFE,&H01
	PRINT "Get up (front)"
	GOSUB key_note
	GOSUB forward_standup
	GOSUB standard_pose
	GOTO main_exit
k26:					' [] 1
	PRINT &HFE,&H01
	PRINT "Sit (toggle)"
	GOSUB key_note
	GOSUB sit_down_pose26
	GOTO main_exit
k27:					' D
	PRINT &HFE,&H01
	PRINT "Step fwd-right"
	GOSUB key_note
	GOSUB right_forward
	GOSUB standard_pose
	GOTO main_exit
k28:					' < 2
	IF AllowTumbles = 1 THEN
		PRINT &HFE,&H01
		PRINT "Left tumble"
		GOSUB key_note
		GOSUB left_tumbling
		SPEED 10
		GOSUB standard_pose
	ELSE
		' Sensor display on: cycles through AD0-AD6 on the LCD
		SensorShow = 1
		SensorIdx = 0
		ShowCount = 0
		PRINT &HFE,&H01
		PRINT "Sensors on"
		PRINT &HFE,&HC0
		PRINT "> 2nd row = off"
		GOSUB key_note
		DELAY 1000
	ENDIF
	GOTO main_exit
k29:					' [] 2
	PRINT &HFE,&H01
	PRINT "Forward punch"
	GOSUB key_note
	GOSUB forward_punch
	SPEED 10
	GOSUB standard_pose
	GOTO main_exit
k30:					' > 2
	IF AllowTumbles = 1 THEN
		PRINT &HFE,&H01
		PRINT "Right tumble"
		GOSUB key_note
		GOSUB righ_tumbling
		SPEED 10
		GOSUB standard_pose
	ELSE
		' Sensor display off
		SensorShow = 0
		PRINT &HFE,&H01
		PRINT "Sensors off"
		GOSUB key_note
	ENDIF
	GOTO main_exit
k31:					' _ 2
	IF AllowTumbles = 1 THEN
		PRINT &HFE,&H01
		PRINT "Back tumble"
		GOSUB key_note
		GOSUB back_tumbling
		SPEED 10
		GOSUB standard_pose
	ELSE
		' Factory key 3 move, displaced by dart loading
		PRINT &HFE,&H01
		PRINT "Sit down"
		GOSUB key_note
		GOSUB sit_down_pose
		DELAY 1000
		GOSUB standard_pose
	ENDIF
	GOTO main_exit
k32:					' G: battery gauge (was "play note E")
	GOSUB key_note
	GOSUB batt_show
	DELAY 3000
	GOTO main_exit
'================================================
' FUEL GAUGE. Estimates charge from the battery voltage (AD6). Voltage sags while
' servos work, so the reading is only meaningful with the robot standing still.
batt_read:					' BattRaw = average of 8 readings; then BattPct
	vt = 0
	FOR n = 1 TO 8
		a1 = AD(6)
		vt = vt + a1
		DELAY 5
	NEXT n
	vt = vt / 8
	BattRaw = vt
	a2 = BattRaw
	GOSUB batt_pct
	RETURN

batt_pct:					' a2 (AD6 value, = volts x 25.6) -> BattPct
	IF BattType = 1 THEN			' 2S LiFePO4: very flat curve, so rough
		IF a2 >= 174 THEN		' 6.8 V
			BattPct = 100
		ELSEIF a2 >= 171 THEN		' 6.7 V
			BattPct = 90
		ELSEIF a2 >= 169 THEN		' 6.6 V
			BattPct = 70
		ELSEIF a2 >= 166 THEN		' 6.5 V
			BattPct = 45
		ELSEIF a2 >= 164 THEN		' 6.4 V
			BattPct = 25
		ELSEIF a2 >= 161 THEN		' 6.3 V
			BattPct = 15
		ELSEIF a2 >= 159 THEN		' 6.2 V
			BattPct = 8
		ELSEIF a2 >= 154 THEN		' 6.0 V
			BattPct = 2
		ELSE
			BattPct = 0
		ENDIF
	ELSE					' 5-cell NiMH
		IF a2 >= 179 THEN		' 7.0 V
			BattPct = 100
		ELSEIF a2 >= 174 THEN		' 6.8 V
			BattPct = 90
		ELSEIF a2 >= 171 THEN		' 6.7 V
			BattPct = 75
		ELSEIF a2 >= 166 THEN		' 6.5 V
			BattPct = 60
		ELSEIF a2 >= 164 THEN		' 6.4 V
			BattPct = 45
		ELSEIF a2 >= 159 THEN		' 6.2 V
			BattPct = 30
		ELSEIF a2 >= 154 THEN		' 6.0 V
			BattPct = 15
		ELSEIF a2 >= 148 THEN		' 5.8 V
			BattPct = 5
		ELSE
			BattPct = 0
		ENDIF
	ENDIF
	RETURN

batt_show:					' LCD: "Batt 6.8V 72%" and a 16-step bar
	GOSUB batt_read
	vt = BattRaw
	vt = vt * 100
	vt = vt / 256
	vw = vt / 10
	vf = vw * 10
	vf = vt - vf
	PRINT &HFE,&H01
	PRINT "Batt "
	PRINT FORMAT(vw,DEC)
	PRINT "."
	PRINT FORMAT(vf,DEC)
	PRINT "V "
	PRINT FORMAT(BattPct,DEC)
	PRINT "%"
	PRINT &HFE,&HC0
	a1 = BattPct / 6
	FOR n = 1 TO 16
		IF n <= a1 THEN
			PRINT "#"
		ELSE
			PRINT "-"
		ENDIF
	NEXT n
	RETURN
'================================================
key_note:					' short beep when a key is accepted
	TEMPO 230
	MUSIC "G"
	RETURN
'================================================
' SENSOR DISPLAY: called from MAIN while SensorShow = 1.
' Shows one sensor at a time (name on line 1, live reading on line 2),
' moving to the next every SHOW_PASSES passes of the main loop.
show_sensor:
	IF ShowCount = 0 THEN
		PRINT &HFE,&H01
		IF SensorIdx = 0 THEN
			PRINT "AD0 Tilt"
		ELSEIF SensorIdx = 1 THEN
			PRINT "AD1 Side dist"
		ELSEIF SensorIdx = 2 THEN
			PRINT "AD2 Light"
		ELSEIF SensorIdx = 3 THEN
			PRINT "AD3 Sonar"
		ELSEIF SensorIdx = 4 THEN
			PRINT "AD4 (unknown)"
		ELSEIF SensorIdx = 5 THEN
			PRINT "AD5 (unknown)"
		ELSE
			PRINT "AD6 Battery"
		ENDIF
	ENDIF
	a1 = AD(SensorIdx)
	PRINT &HFE,&HC0
	PRINT FORMAT(a1,DEC)
	IF SensorIdx = 6 THEN
		' volts = 10 x reading / 256, shown to 0.1 V
		vt = a1
		vt = vt * 100
		vt = vt / 256
		vw = vt / 10
		vf = vw * 10
		vf = vt - vf
		PRINT " = "
		PRINT FORMAT(vw,DEC)
		PRINT "."
		PRINT FORMAT(vf,DEC)
		PRINT "V "
		a2 = a1
		GOSUB batt_pct
		PRINT FORMAT(BattPct,DEC)
		PRINT "%"
	ENDIF
	PRINT "     "				' rubs out longer old readings
	DELAY 100
	ShowCount = ShowCount + 1
	IF ShowCount >= SHOW_PASSES THEN
		ShowCount = 0
		SensorIdx = SensorIdx + 1
		IF SensorIdx > 6 THEN
			SensorIdx = 0
		ENDIF
	ENDIF
	RETURN
'================================================
' SONAR WALKING: one step of obstacle avoidance, called from MAIN while
' SonarTest = 1 (key 2). The remote is checked between steps.
'   clear ahead            -> walk forward
'   blocked                -> turn right and look; clear -> walk
'   still blocked          -> turn left twice (past centre) and look; clear -> walk
'   blocked every way      -> turn round (TURNS_ROUND more left turns)
'   boxed in BOXED_MAX times in a row -> stop sonar walking
' Stops sonar walking if the sonar reads as unplugged, and checks for a fall
' after every move.
sonar_step:
	GOSUB sonar_read
	IF Blocked = 2 THEN GOTO sonar_fault
	IF Blocked = 0 THEN GOTO sonar_walk

	' Blocked ahead: look right
	GOSUB right_turn
	GOSUB fall_check
	IF Fallen = 1 THEN RETURN
	DELAY 300				' let it stop swaying before reading
	GOSUB sonar_read
	IF Blocked = 2 THEN GOTO sonar_fault
	IF Blocked = 0 THEN GOTO sonar_walk

	' Still blocked: look left (two turns: back to centre, then one more)
	GOSUB left_turn
	GOSUB left_turn
	GOSUB fall_check
	IF Fallen = 1 THEN RETURN
	DELAY 300
	GOSUB sonar_read
	IF Blocked = 2 THEN GOTO sonar_fault
	IF Blocked = 0 THEN GOTO sonar_walk

	' Blocked every way: turn round, and give up if this keeps happening
	BoxedCount = BoxedCount + 1
	IF BoxedCount >= BOXED_MAX THEN
		SonarTest = 0
		BoxedCount = 0
		PRINT &HFE,&H01
		PRINT "Boxed in:"
		PRINT &HFE,&HC0
		PRINT "sonar walk off"
		MUSIC "GEC"
		RETURN
	ENDIF
	IF SensorShow = 0 THEN
		PRINT &HFE,&HC0
		PRINT "Turning round   "
	ENDIF
	FOR n = 1 TO TURNS_ROUND
		GOSUB left_turn
	NEXT n
	RETURN					' the next pass reads again before walking

sonar_walk:
	BoxedCount = 0
	GOSUB forward_walk
	RETURN					' MAIN checks for a fall next

sonar_fault:
	SonarTest = 0
	PRINT &HFE,&H01
	PRINT "Sonar fault"
	PRINT &HFE,&HC0
	PRINT "sonar walk off"
	MUSIC "CC"
	RETURN
'------------------------------------------------
' Read the chest sonar (AD3) twice and keep the smaller (nearer) reading,
' and the side sensor (AD1). Sets Blocked: 0 clear, 1 blocked, 2 fault.
sonar_read:
	a1 = AD(3)
	DELAY 50
	a2 = AD(3)
	distanceMain = a2
	IF a1 < a2 THEN
		distanceMain = a1
	ENDIF
	distanceOffset = AD(1)

	Blocked = 0
	IF distanceMain < DIST_MIN THEN
		Blocked = 2			' reads as unplugged
		RETURN
	ENDIF
	IF distanceMain < SONAR_STOP THEN
		Blocked = 1
	ENDIF
	IF SideNear > 0 THEN
		IF distanceOffset >= SideNear THEN
			Blocked = 1
		ENDIF
	ENDIF

	IF SensorShow = 0 THEN
		PRINT &HFE,&H01
		PRINT "Fwd "
		PRINT FORMAT(distanceMain,DEC)
		PRINT " Side "
		PRINT FORMAT(distanceOffset,DEC)
		PRINT &HFE,&HC0
		IF Blocked = 0 THEN
			PRINT "Clear: walk"
		ELSE
			PRINT "Blocked: look"
		ENDIF
	ENDIF
	RETURN
'================================================
robot_voltage:						' [ 10 x Value / 256 = Voltage]
	DIM v AS BYTE

	A = AD(6)

	IF A < BattLow THEN 			' NiMH 5.8 V or LiFePO4 6.2 V (BattType)

	FOR v = 0 TO 2
	OUT 52,1
	DELAY 200
	OUT 52,0
	DELAY 200
	NEXT v

	PRINT &HFE,&H01
	PRINT "Low Voltage"
	ENDIF

	RETURN
'================================================
' FALL CHECK: sets Fallen = 1 if the tilt sensor (AD0) says the robot is
' lying down, confirmed by a second reading 0.3 s later; otherwise 0.
' Leaves the last reading in A (below TILT_MIN = on its front, above
' TILT_MAX = on its back). Used by robot_tilt, standard_pose (so no move
' tries to stand up while the robot is lying down), sonar walking and
' fast walking. A reading above 250 means no tilt sensor: never "fallen".
' The sensor only measures front/back, so it can't see a fall onto a side.
fall_check:
	Fallen = 0
	A = AD(0)
	IF A > 250 THEN RETURN
	IF A < TILT_MIN THEN
		DELAY 300
		A = AD(0)
		IF A < TILT_MIN THEN
			Fallen = 1
		ENDIF
	ELSEIF A > TILT_MAX THEN
		DELAY 300
		A = AD(0)
		IF A > TILT_MAX THEN
			IF A <= 250 THEN
				Fallen = 1
			ENDIF
		ENDIF
	ENDIF
	RETURN
'================================================
' Called every pass of MAIN. If the robot is down: stops sonar walking,
' runs the matching get-up, and counts attempts. After GETUP_MAX failed
' attempts it sets Fallen = 2, and MAIN switches the servos off
' (cant_get_up) rather than thrashing on the floor.
robot_tilt:
	GOSUB fall_check
	IF Fallen = 0 THEN
		GetUpTries = 0
		RETURN
	ENDIF

	IF SonarTest > 0 THEN
		SonarTest = 0
		PRINT &HFE,&H01
		PRINT "Fell over:"
		PRINT &HFE,&HC0
		PRINT "sonar walk off"
		DELAY 1000
	ENDIF

	GetUpTries = GetUpTries + 1
	IF GetUpTries > GETUP_MAX THEN
		Fallen = 2
		RETURN
	ENDIF

	Fallen = 0
	IF A < TILT_MIN THEN GOTO tilt_low
	GOTO tilt_high

tilt_low:
	TEMPO 230
	MUSIC "C"
	PRINT &HFE,&H01
	PRINT "Get up (front)"
	DELAY 500
	GOSUB forward_standup		' ends in standard_pose, which re-checks
	RETURN

tilt_high:
	TEMPO 230
	MUSIC "E"
	PRINT &HFE,&H01
	PRINT "Get up (back)"
	DELAY 500
	GOSUB backward_standup		' ends in standard_pose, which re-checks
	RETURN
'================================================
' Reached from MAIN after GETUP_MAX failed get-ups: servos off, then wait.
' Stand the robot up by hand and press 1 to restart (countdown, read servo
' positions, servos on, stand).
cant_get_up:
	MOTOROFF G24
	DartPowered = 0
	Fallen = 0
	GetUpTries = 0
	SonarTest = 0
	PRINT &HFE,&H01
	PRINT "Can't get up"
	PRINT &HFE,&HC0
	PRINT "Stand me, key 1"
	MUSIC "GEC"
cant_wait:
	A = REMOCON(1)
	A = A - ID
	IF A = 1 THEN GOTO test_passed
	DELAY 100
	GOTO cant_wait
'================================================
sit_down_pose16:
	IF A16 = 0 THEN GOTO standard_pose16
	A16 = 0
	SPEED 10
	MOVE G6A, 100, 151,  23, 140, 101, 100
	MOVE G6D, 100, 151,  23, 140, 101, 100
	MOVE G6B, 100,  30,  80, 100, 100, 100
	MOVE G6C, 100,  30,  80, 100,    , 100	
	WAIT
'== motor power off  ============================
	MOTOROFF G24
	DartPowered = 0			' the dart's trigger servo is off too now
	TEMPO 230
	MUSIC "FEDC"
	RETURN
'================================================
standard_pose16:
	TEMPO 230
	MUSIC "CDE"
	' Same as the start-up: read every servo with a position to read, and
	' leave ch 16 (dart trigger) off. The owner's MOTOR G24 here switched
	' ch 16 on at 100, which releases the dart's catch.
	GETMOTORSET G24,1,1,1,1,1,0,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,1,0
'== motor power on  =============================
	MOTOR G6A
	MOTOR G6B
	MOTOR G6D
	MOTOR 12
	MOTOR 13
	MOTOR 14
	MOTOR 15
	A16 = 1
'================================================
	SPEED 10
	GOSUB standard_pose
	RETURN
'================================================
'================================================
bow_pose:
	MOVE G6A, 100,  58, 135, 160, 100,  100
	MOVE G6D, 100,  58, 135, 160, 100, 100
	MOVE G6B, 100,  30,  80,  ,  ,  ,
	MOVE G6C, 100,  30,  80,  ,  ,  , 
	WAIT
	DELAY 1000
	RETURN
'================================================
standard_pose:
	' Don't try to stand while lying on the floor: MAIN's robot_tilt runs
	' the right get-up instead.
	GOSUB fall_check
	IF Fallen = 1 THEN RETURN
	' 5th value = hip roll (ch 4 and ch 22), centred as in the factory pose
	MOVE G6A, 100,  76, 145,  93, 100,
	MOVE G6D, 100,  76, 145,  93, 100,
	MOVE G6B, 100,  30,  80, 100, , 
	MOVE G6C, 100,  30,  80, 100, , 
	WAIT
	RETURN
'================================================
'================================================
hans_up:
	SPEED 5
	MOVE G6A, 100,  76, 145,  93, 100
	MOVE G6D, 100,  76, 145,  93, 100	
	MOVE G6B, 100, 168, 150
	MOVE G6C, 100, 168, 150
	WAIT
	RETURN
'================================================
'================================================
sit_down_pose:
	SPEED 10
	MOVE G6A, 100, 151,  23, 140, 101, 100
	MOVE G6D, 100, 151,  23, 140, 101, 100
	MOVE G6B, 100,  30,  80, 100, 100, 100
	MOVE G6C, 100,  30,  80, 100,    , 100	
	WAIT
	RETURN
'================================================
'================================================
sit_hans_up:
	SPEED 10
	MOVE G6A, 100, 151,  23, 140, 101, 100,
	MOVE G6D, 100, 151,  23, 140, 101, 100
	MOVE G6B, 100, 168, 150
	MOVE G6C, 100, 168, 150
	WAIT
	RETURN
'================================================
'================================================
foot_up:
	SPEED 5
	MOVE G6A,  85,  71, 152,  91, 112, 100,
	MOVE G6D, 112,  76, 145,  93,  92, 100,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	MOVE G6C, 100,  40,  80,    ,    ,    ,	
	WAIT   
	MOVE G6A,  90,  98, 105, 115, 115, 100,
	MOVE G6D, 116,  74, 145,  98,  93, 100,
	MOVE G6B, 100,  95, 100, 100, 100, 100,
	MOVE G6C, 100, 105, 100, 100,    , 100,
	WAIT
	MOVE G6A, 100, 151,  23, 140, 115, 100,
	WAIT
	DELAY 1000
	MOVE G6A,  85,  71, 152,  91, 112, 100,
	MOVE G6D, 112,  76, 145,  93,  92, 100,
	WAIT
	RETURN
'================================================
'================================================
body_move:
	SPEED 6
	GOSUB body_move1
	GOSUB body_move2
	GOSUB body_move3
	MOVE G6A,  93,  76, 145,  94, 109, 100
	MOVE G6D,  93,  76, 145,  94, 109, 100
	MOVE G6B, 100,  105, 100, , , ,
	MOVE G6C, 100,  105, 100, , , ,
	WAIT
	MOVE G6A, 104, 112,  92, 116, 107
	MOVE G6D,  79,  81, 145,  95, 108
	MOVE G6B, 100, 105, 100
	MOVE G6C, 100, 105, 100
	WAIT
	MOVE G6A,  93,  76, 145,  94, 109, 100
	MOVE G6D,  93,  76, 145,  94, 109, 100
	MOVE G6B, 100,  105, 100, , , ,
	MOVE G6C, 100,  105, 100, , , ,
	WAIT
	MOVE G6D, 104, 112,  92, 116, 107
	MOVE G6A,  79,  81, 145,  95, 108
	MOVE G6B, 100, 105, 100
	MOVE G6C, 100, 105, 100
	WAIT
	MOVE G6A,  93,  76, 145,  94, 109, 100
	MOVE G6D,  93,  76, 145,  94, 109, 100
	MOVE G6B, 100,  105, 100, , , ,
	MOVE G6C, 100,  105, 100, , , ,
	WAIT
	GOSUB body_move3
	GOSUB body_move2
	GOSUB body_move1
RETURN
'================================================
body_move3:
	MOVE G6A, 93,  76, 145,  94, 109, 100
	MOVE G6D, 93,  76, 145,  94, 109, 100
	MOVE G6B,100,  35,  90, , , ,
	MOVE G6C,100,  35,  90, , , ,
	WAIT
	RETURN
'================================================
body_move2:
	MOVE G6D,110,  92, 124,  97,  93, 100
	MOVE G6A, 76,  72, 160,  82, 128, 100
	MOVE G6B,100,  35,  90, , , ,
	MOVE G6C,100,  35,  90, , , ,
	WAIT
	RETURN
'================================================
body_move1:
	MOVE G6A, 85,  71, 152,  91, 112,100
	MOVE G6D,112,  76, 145,  93,  92,100
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
	RETURN
'================================================
'================================================
wing_move:
	DIM i AS BYTE
	SPEED 5
	
	MOVE G6A, 85,  71, 152,  91, 112, 100
	MOVE G6D,112,  76, 145,  93,  92, 100
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
	
	MOVE G6A, 90,  98, 105, 115, 115, 100
	MOVE G6D,116,  74, 145,  98,  93, 100
	MOVE G6B,100, 150, 150, 100, 100, 100
	MOVE G6C,100, 150, 150, 100,    , 100
	WAIT
	
	MOVE G6A, 90, 121,  36, 105, 115, 100
	MOVE G6D,116,  60, 146, 138,  93, 100
	MOVE G6B,100, 150, 150, 100, 100, 100
	MOVE G6C,100, 150, 150, 100,    , 100
	WAIT

	MOVE G6A, 90,  98, 105,  64, 115, 100
	MOVE G6D,116,  50, 160, 160,  93, 100
	MOVE G6B,145, 110, 110, 100, 100, 100
	MOVE G6C,145, 110, 110, 100,    , 100
	WAIT

	FOR i = 10 TO 15
		SPEED i
		MOVE G6B,145,  80,  80, 100, 100, 100
		MOVE G6C,145,  80,  80, 100,    , 100
		WAIT
	
		MOVE G6B,145, 120, 120, 100, 100, 100
		MOVE G6C,145, 120, 120, 100,    , 100
		WAIT
	NEXT i

	DELAY 1000
	SPEED 6

	MOVE G6A, 90,  98, 105,  64, 115, 100
	MOVE G6D,116,  50, 160, 160,  93, 100
	MOVE G6B,100, 160, 180, 100, 100, 100
	MOVE G6C,100, 160, 180, 100,    , 100
	WAIT

	MOVE G6A, 90, 121,  36, 105, 115, 100
	MOVE G6D,116,  60, 146, 138,  93, 100
	MOVE G6B,100, 150, 150, 100, 100, 100
	MOVE G6C,100, 150, 150, 100,    , 100
	WAIT
	SPEED 4

	MOVE G6A, 90,  98, 105, 115, 115, 100
	MOVE G6D,116,  74, 145,  98,  93, 100
	WAIT
	
	MOVE G6A, 85,  71, 152,  91, 112, 100
	MOVE G6D,112,  76, 145,  93,  92, 100
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
	RETURN
'================================================
'================================================
right_shoot:
	SPEED 4
MOVE G6A,112,  56, 180,  79, 104, 100
MOVE G6D, 70,  56, 180,  79, 102, 100
MOVE G6B,110,  45,  70, 100, 100, 100
MOVE G6C, 90,  45,  70, 100,    , 100
WAIT
right_shoot1:
	SPEED 6
MOVE G6A,115,  60, 180,  79,  95, 100
MOVE G6D, 90,  90, 127,  65, 116, 100
MOVE G6B, 80,  45,  70, 100, 100, 100
MOVE G6C,120,  45,  70, 100,    , 100
WAIT
	SPEED 15
	HIGHSPEED SETON
right_shoot2:
MOVE G6A,115,  52, 180,  79,  95, 100
MOVE G6D, 90,  90, 127, 147, 116, 100
MOVE G6B,140,  45,  70, 100, 100, 100
MOVE G6C, 60,  45,  70, 100,    , 100
WAIT
	DELAY 500
	HIGHSPEED SETOFF
right_shoot3:
	SPEED 5
MOVE G6A,115,  76, 145,  93, 102, 100
MOVE G6D, 70,  76, 145,  93, 104, 100
MOVE G6B,110,  45,  70, 100, 100, 100
MOVE G6C, 90,  45,  70, 100,    , 100
WAIT
RETURN	
'================================================
left_shoot:
	SPEED 4
MOVE G6A, 70,  56, 180,  79, 102, 100
MOVE G6D,112,  56, 180,  79, 104, 100
MOVE G6B, 90,  45,  70, 100, 100, 100
MOVE G6C,110,  45,  70, 100,    , 100
WAIT
left_shoot1:
	SPEED 6
MOVE G6A, 90,  90, 127,  65, 116, 100
MOVE G6D,115,  60, 180,  79,  95, 100
MOVE G6B,140,  45,  70, 100, 100, 100
MOVE G6C, 60,  45,  70, 100,    , 100
WAIT
	SPEED 15
	HIGHSPEED SETON
left_shoot2:
MOVE G6A, 90,  90, 127, 147, 116, 100
MOVE G6D,115,  52, 180,  79,  95, 100
MOVE G6B, 60,  45,  70, 100, 100, 100
MOVE G6C,140,  45,  70, 100,    , 100
WAIT
	DELAY 500
	HIGHSPEED SETOFF
left_shoot3:
	SPEED 5
MOVE G6A, 70,  76, 145,  93, 104, 100
MOVE G6D,115,  76, 145,  93, 102, 100
MOVE G6B, 90,  45,  70, 100, 100, 100
MOVE G6C,110,  45,  70, 100,    , 100
WAIT
RETURN
'================================================
'================================================
handstanding:
	GOSUB fall_forward
	GOSUB standard_pose
	GOSUB foot_up2
 	GOSUB standard_pose
	GOSUB back_stand_up
RETURN
'================================================
fall_forward:
	SPEED 10
	MOVE G6A, 100, 155,  25, 140, 100, 100
	MOVE G6D, 100, 155,  25, 140, 100, 100
	MOVE G6B, 130,  50,  85, 100, 100, 100
	MOVE G6C, 130,  50,  85, 100,    , 100
	WAIT
	MOVE G6A,  60, 165,  25, 160, 145, 100
	MOVE G6D,  60, 165,  25, 160, 145, 100
	MOVE G6B, 150,  60,  90, 100, 100, 100
	MOVE G6C, 150,  60,  90, 100,    , 100
	WAIT
	MOVE G6A,  60, 165,  30, 165, 155, 100
	MOVE G6D,  60, 165,  30, 165, 155, 100
	MOVE G6B, 170,  10, 100, 100, 100, 100
	MOVE G6C, 170,  10, 100, 100,    , 100
	WAIT
	SPEED 3
	MOVE G6A,  75, 165,  55, 165, 155, 100
	MOVE G6D,  75, 165,  55, 165, 155, 100
	MOVE G6B, 185,  10, 100, 100, 100, 100
	MOVE G6C, 185,  10, 100, 100,    , 100
	WAIT
	SPEED 10
	MOVE G6A,  80, 155,  85, 150, 150, 100
	MOVE G6D,  80, 155,  85, 150, 150, 100
	MOVE G6B, 185,  40, 60,  100, 100, 100
	MOVE G6C, 185,  40, 60,  100,    , 100
	WAIT
	MOVE G6A, 100, 130, 120,  80, 110, 100
	MOVE G6D, 100, 130, 120,  80, 110, 100
	MOVE G6B, 125, 160,  10, 100, 100, 100
	MOVE G6C, 125, 160,  10, 100,    , 100
	WAIT	
	RETURN
'================================================
foot_up2:
	SPEED 6
	MOVE G6A, 100, 125,  65,  10, 100,    ,  
	MOVE G6D, 100, 125,  65,  10, 100,    , 
	MOVE G6B, 110,  30,  80,    ,    ,    , 
	MOVE G6C, 110,  30,  80,    ,    ,    , 
	SPEED 3
	MOVE G6A, 100, 125,  65,  10, 100,    ,
	MOVE G6D, 100, 125,  65,  10, 100,    ,
	MOVE G6B, 170,  30,  80,    ,    ,    ,
	MOVE G6C, 170,  30,  80,    ,    ,    , 
	WAIT
	DELAY 200
	SPEED 6
	MOVE G6A, 100,  89, 129,  57, 100,    , 
	MOVE G6D, 100,  89, 129,  57, 100,    , 
	MOVE G6B, 180,  30,  80,    ,    ,    ,
	MOVE G6C, 180,  30,  80,    ,    ,    , 
	WAIT
	MOVE G6A, 100,  64, 179,  57, 100,    ,   
	MOVE G6D, 100,  64, 179,  57, 100,    ,  
	MOVE G6B, 190,  50,  80,    ,    ,    ,
	MOVE G6C, 190,  50,  80,    ,    ,    ,
	WAIT
	DELAY 2000
	MOVE G6A, 100,  64, 179,  57, 100,    ,   
	MOVE G6D, 100,  64, 179,  57, 100,    ,   
	MOVE G6B, 190,  50,  80,    ,    ,    ,
	MOVE G6C, 190,  50,  80,    ,    ,    ,
	WAIT
	MOVE G6A, 100,  89, 129,  57, 100,    , 
	MOVE G6D, 100,  89, 129,  57, 100,    ,   
	MOVE G6B, 180,  30,  80,    ,    ,    ,
	MOVE G6C, 180,  30,  80,    ,    ,    ,
	WAIT
	SPEED 3
	MOVE G6A, 100, 125,  65,  10, 100,    , 
	MOVE G6D, 100, 125,  65,  10, 100,    ,   
	MOVE G6B, 170,  30,  80,    ,    ,    ,
	MOVE G6C, 170,  30,  80,    ,    ,    ,
	WAIT
	SPEED 6
	MOVE G6A, 100, 125,  65,  10, 100,    ,   
	MOVE G6D, 100, 125,  65,  10, 100,    ,  
	MOVE G6B, 110,  30,  80,    ,    ,    ,
	MOVE G6C, 110,  30,  80,    ,    ,    ,
	WAIT
	RETURN
'================================================	
back_stand_up:
	SPEED 10
	MOVE G6A, 100, 130, 120,  80, 110, 100
	MOVE G6D, 100, 130, 120,  80, 110, 100
	MOVE G6B, 150, 160,  10, 100, 100, 100
	MOVE G6C, 150, 160,  10, 100,    , 100
	WAIT
	MOVE G6A,  80, 155,  85, 150, 150, 100
	MOVE G6D,  80, 155,  85, 150, 150, 100
	MOVE G6B, 185,  40, 60,  100, 100, 100
	MOVE G6C, 185,  40, 60,  100,    , 100
	WAIT
	MOVE G6A,  75, 165,  55, 165, 155, 100
	MOVE G6D,  75, 165,  55, 165, 155, 100
	MOVE G6B, 185,  10, 100, 100, 100, 100
	MOVE G6C, 185,  10, 100, 100,    , 100
	WAIT	
	MOVE G6A,  60, 165,  30, 165, 155, 100
	MOVE G6D,  60, 165,  30, 165, 155, 100
	MOVE G6B, 170,  10, 100, 100, 100, 100
	MOVE G6C, 170,  10, 100, 100,    , 100
	WAIT	
	MOVE G6A,  60, 165,  25, 160, 145, 100
	MOVE G6D,  60, 165,  25, 160, 145, 100
	MOVE G6B, 150,  60,  90, 100, 100, 100
	MOVE G6C, 150,  60,  90, 100,    , 100
	WAIT	
	MOVE G6A, 100, 155,  25, 140, 100, 100
	MOVE G6D, 100, 155,  25, 140, 100, 100
	MOVE G6B, 130,  50,  85, 100, 100, 100
	MOVE G6C, 130,  50,  85, 100,    , 100
	WAIT	
	RETURN
'================================================	
'================================================
fast_walk: 
DIM A10 AS BYTE
	SPEED 10
	MOVE G6B,100,  30,  90, 100, 100, 100
	MOVE G6C,100,  30,  90, 100,    , 100
	WAIT
	SPEED 7
fast_run01:
	MOVE G6A, 90,  72, 148,  93, 110, 100
	MOVE G6D,108,  75, 145,  93,  95, 100
	WAIT
	SPEED 15
fast_run02:
	MOVE G6A, 90,  95, 105, 115, 110, 100
	MOVE G6D,112,  75, 145,  93,  95, 100
	MOVE G6B, 90,  30,  90, 100, 100, 100
	MOVE G6C,110,  30,  90, 100,    , 100
	WAIT
	SPEED 15
'----------------------------  4 times
	FOR A10 = 1 TO 4

fast_run20:
	MOVE G6A,100,  80, 119, 118, 106, 100
	MOVE G6D,105,  75, 145,  93, 100, 100
	MOVE G6B, 80,  30,  90, 100, 100, 100
	MOVE G6C,120,  30,  90, 100,    , 100
fast_run21:
	MOVE G6A,105,  74, 140, 106, 100, 100
	MOVE G6D, 95, 105, 124,  93, 106, 100
	MOVE G6B,100,  30,  90, 100, 100, 100
	MOVE G6C,100,  30,  90, 100,    , 100
fast_run22:
	MOVE G6D,100,  80, 119, 118, 106, 100
	MOVE G6A,105,  75, 145,  93, 100, 100
	MOVE G6C, 80,  30,  90, 100,    , 100
	MOVE G6B,120,  30,  90, 100, 100, 100
fast_run23:
	MOVE G6D,105,  74, 140, 106, 100, 100
	MOVE G6A, 95, 105, 124,  93, 106, 100
	MOVE G6C,100,  30,  90, 100,    , 100
	MOVE G6B,100,  30,  90, 100, 100, 100

	' Stop running if it has fallen (fall_check only pauses when the
	' first reading looks like a fall)
	GOSUB fall_check
	IF Fallen = 1 THEN RETURN
	NEXT A10
'------------------------------
	SPEED 8
	MOVE G6A, 85,  80, 130,  95, 106, 100
	MOVE G6D,108,  73, 145,  93, 100, 100
	MOVE G6B, 80,  30,  90, 100, 100, 100
	MOVE G6C,120,  30,  90, 100,    , 100
	WAIT
fast_run03:
	MOVE G6A, 90,  72, 148,  93, 110, 100
	MOVE G6D,108,  75, 145,  93,  93, 100
	WAIT
	SPEED 5

	RETURN
'================================================
'================================================
left_turn:
	SPEED 6
	MOVE G6D,  85,  71, 152,  91, 112,   100
	MOVE G6A, 112,  76, 145,  93,  92,  100
	MOVE G6C, 100,  40,  80,    ,    ,    ,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	WAIT

	SPEED 9
	MOVE G6A, 113,  75, 145,  97,  93, 100
	MOVE G6D,  90,  50, 157, 115, 112,  100
	MOVE G6B, 105,  40,  70,    ,    ,    , 
	MOVE G6C,  90,  40,  70,    ,    ,    , 
	WAIT   

	MOVE G6A, 108,  78, 145,  98,  93, 100
	MOVE G6D,  95,  43, 169, 110, 110,  100
	MOVE G6B, 105,  40,  70,    ,    ,    ,
	MOVE G6C,  80,  40,  70,    ,    ,    , 
	WAIT
	RETURN
'================================================
'================================================
right_turn:
	SPEED 6
	MOVE G6A,  85,  71, 152,  91, 112,   100
	MOVE G6D, 112,  76, 145,  93,  92,  100
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	MOVE G6C, 100,  40,  80,    ,    ,    ,
	WAIT

	SPEED 9
	MOVE G6D, 113,  75, 145,  97,  93, 100
	MOVE G6A,  90,  50, 157, 115, 112,  100
	MOVE G6C, 105,  40,  70,    ,    ,    , 
	MOVE G6B,  90,  40,  70,    ,    ,    , 
	WAIT   

	MOVE G6D, 108,  78, 145,  98,  93, 100
	MOVE G6A,  95,  43, 169, 110, 110,  100
	MOVE G6C, 105,  40,  70,    ,    ,    ,
	MOVE G6B,  80,  40,  70,    ,    ,    , 
	WAIT
	RETURN
'================================================
'================================================
forward_walk:

	SPEED 5
MOVE24  85,  71, 152,  91, 112, 100, 100,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 112,  76, 145,  93,  92, 100,
	
	SPEED 14 
'left up
MOVE24  90, 107, 105, 105, 114, 100,  90,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 114,  76, 145,  93,  90, 100,
'---------------------------------------
'left down
MOVE24  90,  56, 143, 122, 114, 100,  80,  40,  80,    ,    ,    , 105,  40,  80,    ,    ,    , 113,  80, 145,  90,  90, 100,
MOVE24  90,  46, 163, 112, 114, 100,  80,  40,  80,    ,    ,    , 105,  40,  80,    ,    ,    , 112,  80, 145,  90,  90, 100,
	
	SPEED 10
'left center
MOVE24 100,  66, 141, 113, 100, 100,  90,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 100,  83, 156,  80, 100, 100,
MOVE24 113,  78, 142, 105,  90, 100, 100,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    ,  90, 102, 136,  85, 114, 100,

	SPEED 14
'right up
MOVE24 113,  76, 145,  93,  90, 100, 100,  40,  80,    ,    ,    ,  90,  40,  80,    ,    ,    ,  90, 107, 105, 105, 114, 100,
			
'right down
MOVE24 113,  80, 145,  90,  90, 100, 105,  40,  80,    ,    ,    ,  80,  40,  80,    ,    ,    ,  90,  56, 143, 122, 114, 100,
MOVE24 112,  80, 145,  90,  90, 100, 105,  40,  80,    ,    ,    ,  80,  40,  80,    ,    ,    ,  90,  46, 163, 112, 114, 100,
		
	SPEED 10
'right center
MOVE24 100,  83, 156,  80, 100, 100, 100,  40,  80,    ,    ,    ,  90,  40,  80,    ,    ,    , 100,  66, 141, 113, 100, 100,
MOVE24  90, 102, 136,  85, 114, 100, 100,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 113,  78, 142, 105,  90, 100,
		
	SPEED 14
'left up
MOVE24  90, 107, 105, 105, 114, 100,  90,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 113,  76, 145,  93,  90, 100,
'---------------------------------------

	SPEED 5
MOVE24  85,  71, 152,  91, 112, 100, 100,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 112,  76, 145,  93,  92, 100,
	
	RETURN
'================================================
'================================================
left_shift:

	SPEED 5
	GOSUB left_shift1
	SPEED 9
	GOSUB left_shift2
	
	GOSUB left_shift3
	GOSUB left_shift4
	
	SPEED 9
	GOSUB left_shift5
	GOSUB left_shift6
	
	RETURN
'================================================
left_shift1:
	MOVE G6A,  85,  71, 152,  91, 112, 100,
	MOVE G6D, 112,  76, 145,  93,  92, 100,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	MOVE G6C, 100,  40,  80,    ,    ,    ,	
	WAIT
	RETURN
'---------------------------
left_shift2:
	MOVE G6D, 110,  92, 124,  97,  93, 100,
	MOVE G6A,  76,  72, 160,  82, 128, 100,
	MOVE G6B, 100,  35,  90,    ,    ,    ,
	MOVE G6C, 100,  35,  90,    ,    ,    ,
	WAIT
	RETURN
'---------------------------
left_shift3:
	MOVE G6A,  93,  76, 145,  94, 109, 100,
	MOVE G6D,  93,  76, 145,  94, 109, 100,
	MOVE G6B, 100,  35,  90,    ,    ,    ,
	MOVE G6C, 100,  35,  90,    ,    ,    ,
	WAIT
	RETURN
'---------------------------
left_shift4:
	MOVE G6A, 110,  92, 124,  97,  93, 100,
	MOVE G6D,  76,  72, 160,  82, 128, 100,
	MOVE G6B, 100,  35,  90,    ,    ,    ,
	MOVE G6C, 100,  35,  90,    ,    ,    ,
	WAIT
	RETURN
'---------------------------
left_shift5:
	MOVE G6D,  86,  83, 135,  97, 114, 100,
	MOVE G6A, 113,  78, 145,  93,  93, 100,
	MOVE G6C,  90,  40,  80,    ,    ,    , 
	MOVE G6B, 100,  40,  80,    ,    ,    , 
	WAIT
	RETURN
'---------------------------	
left_shift6:
	MOVE G6D,  85,  71, 152,  91, 112, 100,
	MOVE G6A, 112,  76, 145,  93,  92, 100,
	MOVE G6C, 100,  40,  80,    ,    ,    ,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	WAIT
	RETURN
'================================================
'================================================
sit_down_pose26:
	IF A26 = 0 THEN GOTO standard_pose26

	A26 = 0
	SPEED 10
	MOVE G6A,100, 151,  23, 140, 101, 100
	MOVE G6D,100, 151,  23, 140, 101, 100
	MOVE G6B,100,  30,  80, 100, 100, 100
	MOVE G6C,100,  30,  80, 100,    , 100	
	WAIT

	RETURN
'================================================
standard_pose26:
	A26 = 1
	MOVE G6A,100,  76, 145,  93, 100,  100
	MOVE G6D,100,  76, 145,  93, 100,   100
	MOVE G6B,100,  30,  80, 100, 100, 100
	MOVE G6C,100,  30,  80, 100,    , 100
	WAIT
	
	RETURN
'================================================
'================================================
right_shift:

	SPEED 5
	GOSUB right_shift1
	
	SPEED 9
	GOSUB right_shift2
	
	GOSUB right_shift3
	
	GOSUB right_shift4
	
	SPEED 9
	GOSUB right_shift5
	GOSUB right_shift6
	
	RETURN
'================================================
right_shift1:
	MOVE G6D,  85,  71, 152,  91, 112,  100
	MOVE G6A, 112,  76, 145,  93,  92, 100
	MOVE G6C, 100,  40,  80,  ,  ,  ,
	MOVE G6B, 100,  40,  80,  ,  ,  ,
	WAIT
	RETURN
	
right_shift2:
	MOVE G6A,110,  92, 124,  97,  93, 100
	MOVE G6D, 76,  72, 160,  82, 128, 100
	MOVE G6B,100,  35,  90, , , ,
	MOVE G6C,100,  35,  90, , , ,
	WAIT
	RETURN

right_shift3:
	MOVE G6A, 93,  76, 145,  94, 109, 100
	MOVE G6D, 93,  76, 145,  94, 109, 100
	MOVE G6B,100,  35,  90, , , ,
	MOVE G6C,100,  35,  90, , , ,
	WAIT
	RETURN

right_shift4:
	MOVE G6D,110,  92, 124,  97,  93, 100
	MOVE G6A, 76,  72, 160,  82, 128, 100
	MOVE G6B,100,  35,  90, , , ,
	MOVE G6C,100,  35,  90, , , ,
	WAIT
	RETURN

right_shift5:
	MOVE G6A, 86,  83, 135,  97, 114, 100
	MOVE G6D,113,  78, 145,  93,  93, 100
	MOVE G6B, 90,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,
	WAIT
	RETURN

right_shift6:
	MOVE G6A, 85,  71, 152,  91, 112, 100
	MOVE G6D,112,  76, 145,  93,  92, 100
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
	RETURN
'================================================	
'================================================
backward_walk:

	SPEED 5
	GOSUB backward_walk1
	
	SPEED 13
	GOSUB backward_walk2
	
	SPEED 7
	GOSUB backward_walk3
	GOSUB backward_walk4
	GOSUB backward_walk5

	SPEED 13
	GOSUB backward_walk6
		
	SPEED 7
	GOSUB backward_walk7
	GOSUB backward_walk8
	GOSUB backward_walk9

	SPEED 13
	GOSUB backward_walk2

	SPEED 5
	GOSUB backward_walk1

	RETURN
'================================================
backward_walk1:
	MOVE G6A, 85,  71, 152,  91, 112, 100
	MOVE G6D,112,  76, 145,  93,  92, 100
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
	RETURN

backward_walk2:
	MOVE G6A, 90, 107, 105, 105, 114, 100
	MOVE G6D,113,  78, 145,  93,  90, 100
	MOVE G6B, 90,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,
	WAIT
	RETURN
	
backward_walk9:
	MOVE G6A, 90,  56, 143, 122, 114, 100
	MOVE G6D,113,  80, 145,  90,  90, 100
	MOVE G6B, 80,  40,  80, , , ,
	MOVE G6C,105,  40,  80, , , ,
	WAIT
	RETURN

backward_walk8:
	MOVE G6A,100,  62, 146, 108, 100, 100
	MOVE G6D,100,  88, 140,  86, 100, 100
	MOVE G6B, 90,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,
	WAIT
	RETURN
		
backward_walk7:
	MOVE G6A,113,  76, 142, 105,  90, 100
	MOVE G6D, 90,  96, 136,  85, 114,  100
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , , 
	WAIT
	RETURN

backward_walk6:
	MOVE G6D, 90, 107, 105, 105, 114, 100
	MOVE G6A,113,  78, 145,  93,  90, 100
	MOVE G6C,90,  40,  80, , , , 
	MOVE G6B,100,  40,  80, , , , 
	WAIT
	RETURN

backward_walk5:
	MOVE G6D, 90,  56, 143, 122, 114, 100
	MOVE G6A,113,  80, 145,  90,  90, 100
	MOVE G6C,80,  40,  80, , , , 
	MOVE G6B,105,  40,  80, , , , 
	WAIT
	RETURN

backward_walk4:
	MOVE G6D,100,  62, 146, 108, 100,  100
	MOVE G6A,100,  88, 140,  86, 100, 100
	MOVE G6C,90,  40,  80, , ,,
	MOVE G6B,100,  40,  80, , , , 
	WAIT
	RETURN

backward_walk3:
	MOVE G6D,113,  76, 142, 105,  90, 100
	MOVE G6A, 90,  96, 136,  85, 114, 100
	MOVE G6C,100,  40,  80, , , ,
	MOVE G6B,100,  40,  80, , , ,
	WAIT
	RETURN
'================================================
'================================================
forward_tumbling:

SPEED 8
GOSUB standard_pose
MOVE G6A,100, 155,  20, 140, 100, 100
MOVE G6D,100, 155,  20, 140, 100, 100
MOVE G6B,130,  50,  85, 100, 100, 100
MOVE G6C,130,  50,  85, 100,    , 100
WAIT

MOVE G6A, 60, 165,  30, 165, 155, 100
MOVE G6D, 60, 165,  30, 165, 155, 100
MOVE G6B,170,  10, 100, 100, 100, 100
MOVE G6C,170,  10, 100, 100,    , 100
WAIT

MOVE G6A, 75, 165,  55, 165, 155, 100
MOVE G6D, 75, 165,  55, 165, 155, 100
MOVE G6B,185,  10, 100, 100, 100, 100
MOVE G6C,185,  10, 100, 100,    , 100
WAIT

MOVE G6A, 80, 155,  85, 150, 150, 100
MOVE G6D, 80, 155,  85, 150, 150, 100
MOVE G6B,185,  40, 60,  100, 100, 100
MOVE G6C,185,  40, 60,  100,    , 100
WAIT

MOVE G6A,100, 130, 120,  80, 110, 100
MOVE G6D,100, 130, 120,  80, 110, 100
MOVE G6B,130, 160,  10, 100, 100, 100
MOVE G6C,130, 160,  10, 100,    , 100
WAIT

MOVE G6A,100, 160, 110, 140, 100, 100
MOVE G6D,100, 160, 110, 140, 100, 100
MOVE G6B,140,  70,  20, 100, 100, 100
MOVE G6C,140,  70,  20, 100,    , 100
WAIT

SPEED 15
MOVE G6A,100,  56, 110,  26, 100, 100
MOVE G6D,100,  71, 177, 162, 100, 100
MOVE G6B,170,  40,  50, 100, 100, 100
MOVE G6C,170,  40,  50, 100,    , 100
WAIT

MOVE G6A,100,  62, 110,  15, 100, 100
MOVE G6D,100,  71, 128, 113, 100, 100
MOVE G6B,190,  40,  50, 100, 100, 100
MOVE G6C,190,  40,  50, 100,    , 100
WAIT

SPEED 15
MOVE G6A,100,  55, 110,  15, 100, 100
MOVE G6D,100,  55, 110,  15, 100, 100
MOVE G6B,190,  40,  50, 100, 100, 100
MOVE G6C,190,  40,  50, 100,    , 100
WAIT

SPEED 10

MOVE G6A,100, 110, 100,  15, 100, 100
MOVE G6D,100, 110, 100,  15, 100, 100
MOVE G6B,170, 160, 115, 100, 100, 100
MOVE G6C,170, 160, 115, 100,    , 100
WAIT

MOVE G6A,100, 170,  70,  15, 100, 100
MOVE G6D,100, 170,  70,  15, 100, 100
MOVE G6B,190, 170, 120, 100, 100, 100
MOVE G6C,190, 170, 120, 100,    , 100
WAIT

MOVE G6A,100, 170,  30, 110, 100, 100
MOVE G6D,100, 170,  30, 110, 100, 100
MOVE G6B,190,  40,  60, 100, 100, 100
MOVE G6C,190,  40,  60, 100,    , 100
WAIT

GOSUB sit_pose
GOSUB standard_pose
RETURN
'================================================
sit_pose:

	SPEED 10
	MOVE G6A,100, 151,  23, 140, 101, 100,
	MOVE G6D,100, 151,  23, 140, 101, 100,
	MOVE G6B,100,  30,  80, 100, 100, 100,
	MOVE G6C,100,  30,  80, 100,    , 100,	
	WAIT
	RETURN
'================================================
'================================================
left_tumbling:

SPEED 8
MOVE G6A,100, 135,  60, 123, 100, 100
MOVE G6D,100, 135,  60, 123, 100, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100,    , 100
WAIT


DELAY 100
SPEED 3
MOVE G6A,114, 135,  60, 123, 105, 100
MOVE G6D, 88, 110,  91, 116, 100, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100,    , 100
WAIT
DELAY 100
MOVE G6A,114, 135,  60, 123, 105, 100
MOVE G6D,89,  135,  60, 123, 100, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100,    , 100
WAIT

MOVE G6A,120, 135,  60, 123, 110, 100
MOVE G6D, 89, 135,  60, 123, 130, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100,    , 100
WAIT

SPEED 4
MOVE G6A,120, 135,  60, 123, 120, 100
MOVE G6D,89,  135,  60, 123, 158, 100
MOVE G6B,100, 165, 185, 100, 100, 100
MOVE G6C,100, 165, 185, 100,    , 100
WAIT

SPEED 8
MOVE G6A,120, 131,  60, 123, 185, 100
MOVE G6D,120, 131,  60, 123, 183, 100
MOVE G6B,100, 165, 185, 100, 100, 100
MOVE G6C,100, 165, 185, 100,    , 100
WAIT

DELAY 200

SPEED 5
MOVE G6A,120, 131,  60, 123, 185, 100
MOVE G6D,120, 131,  60, 123, 183, 100
MOVE G6B,100, 120, 145, 100, 100, 100
MOVE G6C,100, 120, 145, 100,    , 100
WAIT

SPEED 6

MOVE G6A, 86, 112,  73, 127, 101, 100
MOVE G6D,105, 131,  60, 123, 183, 100
MOVE G6B,100, 120, 145, 100, 100, 100
MOVE G6C,100, 120, 145, 100,    , 100
WAIT

SPEED 3
MOVE G6A, 86, 118,  73, 127, 101, 100
MOVE G6D,112, 131,  62, 123, 133, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100,    , 100
WAIT

SPEED 3
MOVE G6A, 88, 115,  86, 115,  90, 100
MOVE G6D,107, 135,  62, 123, 113, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100,    , 100
WAIT

SPEED 4
MOVE G6A,100, 135,  60, 123, 100, 100
MOVE G6D,100, 135,  60, 123, 100, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100,    , 100
WAIT

RETURN
'================================================
'================================================
forward_punch:
	SPEED 15
	MOVE G6A, 92, 100, 110, 100, 107, 100
	MOVE G6D, 92, 100, 110, 100, 107, 100
	MOVE G6B,190, 150,  10, 100, 100, 100
	MOVE G6C,190, 150,  10, 100,    , 100
	WAIT
	SPEED 15
	HIGHSPEED SETON

	MOVE G6B,190,  10,  75, 100, 100, 100
	MOVE G6C,190, 140,  10, 100,    , 100
	WAIT
	DELAY 500
	MOVE G6B,190, 140,  10, 100, 100, 100
	MOVE G6C,190,  10,  75, 100,    , 100
	WAIT
	DELAY 500
	
	MOVE G6A, 92, 100, 113, 100, 107, 100
	MOVE G6D, 92, 100, 113, 100, 107, 100
	MOVE G6B,190, 150,  10, 100, 100, 100
	MOVE G6C,190, 150,  10, 100,    , 100
	WAIT
	
	HIGHSPEED SETOFF
	MOVE G6A,100, 115,  90, 110, 100, 100
	MOVE G6D,100, 115,  90, 110, 100, 100
	MOVE G6B,100,  80,  60, 100, 100, 100
	MOVE G6C,100,  80,  60, 100,    , 100
	WAIT
	RETURN
'================================================
'================================================
righ_tumbling:

SPEED 8
MOVE G6A,100, 135,  60, 123, 100, 100
MOVE G6D,100, 135,  60, 123, 100, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100,    , 100
WAIT
DELAY 100

SPEED 3
MOVE G6A, 83, 110,  91, 116, 100, 100
MOVE G6D,114, 135,  60, 123, 105, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100,    , 100
WAIT
DELAY 100

MOVE G6A,89,  135,  60, 123, 100, 100
MOVE G6D,114, 135,  60, 123, 105, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100,    , 100
WAIT

MOVE G6A, 89, 135,  60, 123, 130, 100
MOVE G6D,120, 135,  60, 123, 110, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100,    , 100
WAIT

SPEED 4
MOVE G6A,89,  135,  60, 123, 158, 100
MOVE G6D,120, 135,  60, 123, 120, 100
MOVE G6B,100, 165, 185, 100, 100, 100
MOVE G6C,100, 165, 185, 100,    , 100
WAIT

SPEED 8
MOVE G6A,120, 131,  60, 123, 183, 100
MOVE G6D,120, 131,  60, 123, 185, 100
MOVE G6B,100, 165, 185, 100, 100, 100
MOVE G6C,100, 165, 185, 100,    , 100
WAIT

DELAY 200

SPEED 5
MOVE G6A,120, 131,  60, 123, 183, 100
MOVE G6D,120, 131,  60, 123, 185, 100
MOVE G6B,100, 120, 145, 100, 100, 100
MOVE G6C,100, 120, 145, 100,    , 100
WAIT

SPEED 6
MOVE G6A,105, 131,  60, 123, 183, 100
MOVE G6D, 86, 112,  73, 127, 101, 100
MOVE G6B,100, 120, 145, 100, 100, 100
MOVE G6C,100, 120, 145, 100,    , 100
WAIT

SPEED 3
MOVE G6A,112, 131,  62, 123, 133, 100
MOVE G6D, 86, 118,  73, 127, 101, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100,    , 100
WAIT

SPEED 3
MOVE G6A,107, 135,  62, 123, 113, 100
MOVE G6D, 88, 115,  89, 115,  90, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100,    , 100
WAIT

SPEED 4
MOVE G6A,100, 135,  60, 123, 100, 100
MOVE G6D,100, 135,  60, 123, 100, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100,    , 100
WAIT

RETURN
'================================================
'================================================
back_tumbling:

SPEED 8
GOSUB standard_pose
MOVE G6A, 100, 170,  71,  23, 100, 100
MOVE G6D, 100, 170,  71,  23, 100, 100
MOVE G6B,  80,  50,  70, 100, 100, 100
MOVE G6C,  80,  50,  70, 100,    , 100
WAIT

MOVE G6A, 100, 133,  71,  23, 100, 100
MOVE G6D, 100, 133,  71,  23, 100, 100
MOVE G6B,  10,  96,  15, 100, 100, 100
MOVE G6C,  10,  96,  14, 100,    , 100
WAIT

MOVE G6A, 100, 133,  49,  23, 100, 100
MOVE G6D, 100, 133,  49,  23, 100, 100
MOVE G6B,  45, 116,  15, 100, 100, 100
MOVE G6C,  45, 116,  14, 100,    , 100
WAIT

MOVE G6A, 100, 133,  49,  23, 100, 100
MOVE G6D, 100,  70, 180, 160, 100, 100
MOVE G6B,  45,  50,  70, 100, 100, 100
MOVE G6C,  45,  50,  70, 100,    , 100
WAIT

SPEED 15
MOVE G6A, 100, 133, 180, 160, 100, 100
MOVE G6D, 100, 133, 180, 160, 100, 100
MOVE G6B,  10,  50,  70, 100, 100, 100
MOVE G6C,  10,  50,  70, 100,    , 100
WAIT

HIGHSPEED SETON
MOVE G6A, 100,  95, 180, 160, 100, 100
MOVE G6D, 100,  95, 180, 160, 100, 100
MOVE G6B, 160,  50,  70, 100, 100, 100
MOVE G6C, 160,  50,  70, 100,    , 100
WAIT

HIGHSPEED SETOFF

MOVE G6A, 100, 130, 120,  80, 110, 100
MOVE G6D, 100, 130, 120,  80, 110, 100
MOVE G6B, 130, 160,  10, 100, 100, 100
MOVE G6C, 130, 160,  10, 100,    , 100
WAIT
	
GOSUB back_standing

RETURN
'================================================
back_standing:

	SPEED 10
	
	MOVE G6A,100, 130, 120,  80, 110, 100
	MOVE G6D,100, 130, 120,  80, 110, 100
	MOVE G6B,150, 160,  10, 100, 100, 100
	MOVE G6C,150, 160,  10, 100,    , 100
	WAIT
	
	MOVE G6A, 80, 155,  85, 150, 150, 100
	MOVE G6D, 80, 155,  85, 150, 150, 100
	MOVE G6B,185,  40, 60,  100, 100, 100
	MOVE G6C,185,  40, 60,  100,    , 100
	WAIT
		
	MOVE G6A, 75, 165,  55, 165, 155, 100
	MOVE G6D, 75, 165,  55, 165, 155, 100
	MOVE G6B,185,  10, 100, 100, 100, 100
	MOVE G6C,185,  10, 100, 100,    , 100
	WAIT	
	
	MOVE G6A, 60, 165,  30, 165, 155, 100
	MOVE G6D, 60, 165,  30, 165, 155, 100
	MOVE G6B,170,  10, 100, 100, 100, 100
	MOVE G6C,170,  10, 100, 100,    , 100
	WAIT	
	
	MOVE G6A, 60, 165,  25, 160, 145, 100
	MOVE G6D, 60, 165,  25, 160, 145, 100
	MOVE G6B,150,  60,  90, 100, 100, 100
	MOVE G6C,150,  60,  90, 100,    , 100
	WAIT	
	
	MOVE G6A,100, 155,  25, 140, 100, 100
	MOVE G6D,100, 155,  25, 140, 100, 100
	MOVE G6B,130,  50,  85, 100, 100, 100
	MOVE G6C,130,  50,  85, 100,    , 100
	WAIT	

	RETURN
'================================================
'================================================
left_attack:
	SPEED 7
	GOSUB left_attack1
	
	SPEED 12
	HIGHSPEED SETON
	MOVE G6A, 98, 157,  20, 134, 110, 100
	MOVE G6D, 57, 115,  77, 125, 134,  100
	MOVE G6B,107, 135, 108, 100, 100, 100
	MOVE G6C,112,  92,  99, 100,    , 100
	WAIT
	DELAY 1000
	HIGHSPEED SETOFF
	SPEED 15
	GOSUB sit_pose
	RETURN
'================================================
left_attack1:
	MOVE G6A,  85,  71, 152,  91, 107,  100
	MOVE G6D, 108,  76, 145,  93, 100, 100
	MOVE G6B, 100,  40,  80,  ,  ,  ,
	MOVE G6C, 100,  40,  80,  ,  ,  ,
	WAIT
	RETURN
'================================================
'================================================
right_attack:
	SPEED 7
	GOSUB right_attack1
	
	SPEED 12
	HIGHSPEED SETON
	MOVE G6D, 98, 157,  20, 134, 110, 100
	MOVE G6A, 57, 115,  77, 125, 134, 100
	MOVE G6B,112,  92,  99, 100, 100, 100
	MOVE G6C,107, 135, 108, 100,    , 100
	WAIT	
	DELAY 1000
	HIGHSPEED SETOFF
	SPEED 15
	GOSUB sit_pose
	RETURN
'================================================
right_attack1:
	MOVE G6D,  85,  71, 152,  91, 107,  100
	MOVE G6A, 108,  76, 145,  93, 100, 100
	MOVE G6C, 100,  40,  80,  ,  ,  ,
	MOVE G6B, 100,  40,  80,  ,  ,  ,
	WAIT
	RETURN
'================================================
'================================================
left_forward:
	SPEED 7
	
	MOVE G6A,  85,  71, 152,  91, 107,  100
	MOVE G6D, 108,  76, 145,  93, 100, 100
	MOVE G6B, 130,  40,  80,  ,  ,  ,
	MOVE G6C,  70,  40,  80,  ,  ,  ,
	WAIT
	
	SPEED 12
	HIGHSPEED SETON
	
	MOVE G6A, 107, 164,  21, 125,  93
	MOVE G6D,  66, 163,  85,  65, 130	
	MOVE G6B, 189,  40,  77
	MOVE G6C,  50,  72,  86
	WAIT
	
	DELAY 1000
	HIGHSPEED SETOFF
	
	GOSUB sit_pose
	RETURN
	
'================================================
'================================================
right_forward:
	SPEED 7
	MOVE G6D,  85,  71, 152,  91, 107,  100
	MOVE G6A, 108,  76, 145,  93, 100,  100
	MOVE G6C, 130,  40,  80,  ,  ,  ,
	MOVE G6B,  70,  40,  80,  ,  ,  ,
	WAIT
	
	SPEED 10
	HIGHSPEED SETON
	MOVE G6D, 107, 164,  21, 125,  93
	MOVE G6A,  66, 163,  85,  65, 130		
	MOVE G6C, 189,  40,  77
	MOVE G6B,  50,  72,  86
	WAIT
	
	DELAY 1000
	HIGHSPEED SETOFF
	
	GOSUB sit_pose
	RETURN	
'================================================
'================================================
forward_standup:

	SPEED 10
	
	MOVE G6A,100, 130, 120,  80, 110, 100
	MOVE G6D,100, 130, 120,  80, 110, 100
	MOVE G6B,150, 160,  10, 100, 100, 100
	MOVE G6C,150, 160,  10, 100,    , 100
	WAIT
	
	MOVE G6A, 80, 155,  85, 150, 150, 100
	MOVE G6D, 80, 155,  85, 150, 150, 100
	MOVE G6B,185,  40, 60,  100, 100, 100
	MOVE G6C,185,  40, 60,  100,    , 100
	WAIT
		
	MOVE G6A, 75, 165,  55, 165, 155, 100
	MOVE G6D, 75, 165,  55, 165, 155, 100
	MOVE G6B,185,  10, 100, 100, 100, 100
	MOVE G6C,185,  10, 100, 100,    , 100
	WAIT	
	
	MOVE G6A, 60, 165,  30, 165, 155, 100
	MOVE G6D, 60, 165,  30, 165, 155, 100
	MOVE G6B,170,  10, 100, 100, 100, 100
	MOVE G6C,170,  10, 100, 100,    , 100
	WAIT	
	
	MOVE G6A, 60, 165,  25, 160, 145, 100
	MOVE G6D, 60, 165,  25, 160, 145, 100
	MOVE G6B,150,  60,  90, 100, 100, 100
	MOVE G6C,150,  60,  90, 100,    , 100
	WAIT	
	
	MOVE G6A,100, 155,  25, 140, 100, 100
	MOVE G6D,100, 155,  25, 140, 100, 100
	MOVE G6B,130,  50,  85, 100, 100, 100
	MOVE G6C,130,  50,  85, 100,    , 100
	WAIT
	
	GOSUB standard_pose
	
	RETURN
'================================================
'================================================
backward_standup:

	SPEED 10
	
	MOVE G6A,100,  10, 100, 115, 100, 100
	MOVE G6D,100,  10, 100, 115, 100, 100
	MOVE G6B,100, 130,  10, 100, 100, 100
	MOVE G6C,100, 130,  10, 100,    , 100
	WAIT

	MOVE G6A,100,  10,  83, 140, 100, 100
	MOVE G6D,100,  10,  83, 140, 100, 100
	MOVE G6B, 20, 130,  10, 100, 100, 100
	MOVE G6C, 20, 130,  10, 100,    , 100
	WAIT

	MOVE G6A,100, 126,  60,  50, 100, 100
	MOVE G6D,100, 126,  60,  50, 100, 100
	MOVE G6B, 20,  30,  90, 100, 100, 100
	MOVE G6C, 20,  30,  90, 100,    , 100
	WAIT
	
	MOVE G6A,100, 165,  70,  15, 100, 100
	MOVE G6D,100, 165,  70,  15, 100, 100
	MOVE G6B, 30,  20,  95, 100, 100, 100
	MOVE G6C, 30,  20,  95, 100,    , 100
	WAIT
	
	MOVE G6A,100, 165,  40, 100, 100, 100
	MOVE G6D,100, 165,  40, 100, 100, 100
	MOVE G6B,110,  70,  50, 100, 100, 100
	MOVE G6C,110,  70,  50, 100,    , 100
	WAIT
	
	GOSUB standard_pose
	RETURN
'=================================================

















'***************pushup ********************************
'to run the push-ups, run the routine pushup

pushup:
SPEED 10
GOSUB sit2

'lean forward
MOVE G6A, 98, 161,  26, 160, 103, 100
MOVE G6B,180,  17,  98,    ,    ,    
MOVE G6C,177,  20,  91,    ,    ,    
MOVE G6D, 99, 158,  27, 157, 102, 100
	WAIT

'hands down
MOVE G6A,100, 163,  60, 154, 102,    
MOVE G6B,180,  17,  98,    ,    ,    
MOVE G6C,177,  20,  91,    ,    ,    
MOVE G6D,100, 164,  63, 148, 100,    
	WAIT
	
'extend legs
MOVE G6A,100, 61, 157,  74, 105,    

MOVE G6D,100, 61, 167,  68,  99,    
	WAIT

	
FOR i = 0 TO 5
'bend arms
MOVE G6A,100, 61, 157,  74, 105,    
MOVE G6B,180,  89,  11, 100, 100, 100
MOVE G6C,177,  84,  11, 100,    , 100
MOVE G6D,100, 61, 166,  68,  98, 100
	WAIT

'straighten arms
MOVE G6B,181,  17,  98,    ,    ,    
MOVE G6C,177,  22,  92,    ,    ,    
	WAIT	
NEXT i

GOSUB one_hand_pushup
RETURN

'*********************************************************
'stand up from forward pushup
standup:

'legs out
SPEED 15
MOVE G6A, 76, 165,  54, 162, 156,
MOVE G6B,181,  17,  98,    ,    ,    
MOVE G6C,177,  22,  92,    ,    ,  
MOVE G6D, 76, 165,  54, 162, 156,    
	WAIT


'tilt body back
MOVE G6A, 76, 165,  54, 162, 156, 100
MOVE G6B,163,  17,  98, 100, 100, 100
MOVE G6C,163,  17,  98, 100,    , 100
MOVE G6D, 76, 165,  54, 162, 156, 100
	WAIT


' lean back for stand up
MOVE G6A, 60, 164,  21, 162, 136,    
MOVE G6B,145,  17,  98, 100, 100, 100
MOVE G6C,145,  17,  98, 100,    , 100
MOVE G6D, 60, 164,  21, 162, 136,    
	WAIT


GOSUB standard_pose
RETURN

'*******************one hand pushup********************************

one_hand_pushup:

'spread left leg 
MOVE G6A,100,  60, 156, 100, 162, 100

MOVE G6C,160,  13,  88, 100,    , 100
MOVE G6D,103,  59, 162,  71,  96, 100
	WAIT

'lift left arm
MOVE G6B,181, 169, 178, 100, 100, 100
	WAIT

FOR i = 0 TO 5
'bend arms

MOVE G6C,177,  84,  11, 100,    , 100
	WAIT

'straighten arms
MOVE G6C,177,  22,  92,    ,    ,    
	WAIT	
NEXT i

'move left arm back
MOVE G6B,180,  17,  98,    ,    ,    
	WAIT
	
GOSUB standup


RETURN


'***************************************
'Sit

Sit2:
MOVE G6A, 97, 156,  26, 130, 102,    
MOVE G6B,100,  96,  99, 100, 100, 100
MOVE G6C,100, 102,  98, 100,    , 100
MOVE G6D, 97, 161,  27, 128, 104,    
	WAIT
RETURN

'***************************************
begin_pushup:
	GOSUB mv_begin_pushup	' library move (switch_program.py)
	RETURN
'================================================
jump:

'sit down (slightly)
MOVE G6C,102,  98, 100, 101,    , 100
MOVE G6B,101, 104, 100,  97, 100, 100
WAIT
MOVE G6A, 100, 161,  22, 135, 100, 100
MOVE G6D, 100, 153,  22, 138, 100, 100


'MOVE G6A,100, 110,  95, 100, 100, 100
'MOVE G6D,100, 110,  95, 100, 100, 100
WAIT
DELAY 500

'jump
ACCEL 15
SPEED 25
MOVE G6A,, 60, 160,,,
MOVE G6D,, 60, 160,,,
WAIT
DELAY 1000


ACCEL 3
SPEED 5
GOTO standard_pose

RETURN

'===============================================
grab:

FOR count = 0 TO 2
	'Legs
	MOVE G6A,101, 102,  89, 130, 100, 100
	MOVE G6D,103,  90,  92, 133,  98, 100
	WAIT
	
	'Arms up
	MOVE G6C,165,  32,  82, 101,    , 100
	MOVE G6B,165,  31,  80,  97, 100, 100
	WAIT
	
	SPEED 25
	
	FOR i=0 TO 10
		'Open
		MOVE G6B,165,  32,  82,  67, 100, 100
		MOVE G6C,165,  31,  80, 131,    , 100
		
		'Close
		MOVE G6B,165,  32,  82,  96, 100, 100
		MOVE G6C,165,  31,  80, 102,    , 100
	NEXT i
	SPEED 5
	WAIT

	GOSUB standard_pose		' was GOTO, which left the loop after one grab
NEXT count

RETURN

'================================================
dart_load:

IF DartPowered = 0 THEN		' switch the trigger servo on only when the dart is first used
	MOTOR 16
	DartPowered = 1
ENDIF

IF DartLoaded > 0 THEN
	'UNLoad Dart
	MOVE G6C,,,,,100,
	DartLoaded = 0	
ELSE
	'Load Dart
	MOVE G6C,,,,,160,
	DartLoaded = 1	
ENDIF

RETURN


'====================================================
dart_aim:

MOVE G6C,184,  32,  82, 101, , 
WAIT
MOVE G6C,187,  93,  73, 171, , 
WAIT
MOVE G6C,188,  18,  24,  44, , 
WAIT
MOVE G6C,188,  22,  95, 112, , 

GOSUB dart_load
GOSUB standard_pose

RETURN














'===========================================
wave:
SPEED 10

'GOSUB x

'PTP SETON
'HIGHSPEED SETON

'legs
	MOVE G6A, 100, 151,  23, 140, 101, 100
	MOVE G6D, 100, 151,  23, 140, 101, 100
	MOVE G6B, 100,  30,  80, 100, 100, 100
	MOVE G6C, 100,  30,  80, 100,    , 100	
WAIT
PTP SETOFF

ACCEL 15

FOR i = 0 TO 2
	'arms pos 1
	MOVE G6B, 100, 180,  10, 100, 100, 100
	DELAY 500
	MOVE G6C,100, 180,  10, 100,    , 100
	WAIT
	MOVE G6B, 100,  10, 180, , , 
	DELAY 1
	MOVE G6C, 100,  10, 180, 100,    , 100
	WAIT
NEXT i

ACCEL 3

PTP SETON

GOSUB standard_pose

RETURN

'======================================================
smash:
SPEED 5

FOR i = 0 TO 5
	MOVE G6B,180,  10,  80, 100, 100, 100
	MOVE G6C,180,  10,  80, 100,    , 100
	WAIT
	MOVE G6B,180,  10,  80, 100, 100, 100
	MOVE G6C,180,  10,  80, 100,    , 100
	WAIT
NEXT i


GOSUB standard_pose
RETURN


'===================================
kungfu_routine:

GOSUB bow_pose

'swing arms
MOVE G6B,168, 137, 131,  96, 100, 100
MOVE G6C,174,  50,  74, 101,    , 100
WAIT

'Move
MOVE G6B,185, 134,  86,  66, 100, 100
WAIT

'Open and close hands
MOVE G6B,185, 134,  86, 157, 100, 100
WAIT
MOVE G6B,185, 134,  86,  60, 100, 100
WAIT

'Move arms to front
MOVE G6C,162,  19,  56, 112,    , 100
MOVE G6B,160,  25,  44,  96, 100, 100

'Move right arm 
MOVE G6C,179,  31,  65, 112,    , 100

'Stop to load
DELAY 5000

'Turn away

'keep aim

'fire

'turn away

'walk away


'GOSUB fast_arms
'GOSUB fast_arms1





GOSUB standard_pose

RETURN










arm_breathe:
count = 4 ' sets number of times routine is played out
GOSUB spread_legsL
	SPEED 4
	MOVE G6A,  93,  76, 145,  94, 109, 100,
	MOVE G6D,  93,  76, 145,  94, 109, 100,
  	MOVE G6B, 136,  32,  73,  ,  ,  , 
	MOVE G6C, 134,  32,  74,  ,  ,  , 

	MOVE G6A,  93,  76, 145,  94, 109, 100,
	MOVE G6D,  93,  76, 145,  94, 109, 100,
	MOVE G6B, 144,  20,  30,  ,  ,  , 
	MOVE G6C, 144,  20,  31,  ,  ,  , 
	WAIT
DELAY 250
	WAIT
FOR i = 1 TO count
	SPEED 3
	MOVE G6A,  93,  76, 145,  88, 109, 100,
	MOVE G6D,  93,  76, 145,  88, 109, 100,
	MOVE G6B, 188,  24,  12,  ,  ,  , 
	MOVE G6C, 189,  23,  12,  ,  ,  , 
	WAIT
	DELAY 500
	WAIT
	SPEED 2
	MOVE G6A,  93,  76, 145,  94, 109, 100,
	MOVE G6D,  93,  76, 145,  94, 109, 100,
	MOVE G6B, 140,  15,  37,  ,  ,  , 
	MOVE G6C, 139,  14,  37,  ,  ,  , 
	WAIT
	DELAY 250
	WAIT
NEXT i
	WAIT
DELAY 125
	SPEED 8
	MOVE G6A,  93,  76, 145,  94, 109, 100,
	MOVE G6D,  93,  76, 145,  94, 109, 100,
	MOVE G6B, 144,  20,  30,  ,  ,  , 
	MOVE G6C, 144,  20,  31,  ,  ,  , 

	SPEED 8
	MOVE G6A,  93,  76, 145,  94, 109, 100,
	MOVE G6D,  93,  76, 145,  94, 109, 100,
	MOVE G6B, 136,  32,  73,  ,  ,  , 
	MOVE G6C, 134,  32,  74,  ,  ,  , 
	WAIT
GOSUB combine_legsR
	WAIT
GOSUB standard_pose
WAIT
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

shoulder_shrug_fwd:
count = 4 ' sets number of times routine is played out
SPEED 4
FOR i = 1 TO count
	SPEED 4
	MOVE G6A, 100,  76, 145,  93, 100
	MOVE G6D, 100,  76, 145,  93, 100
	MOVE G6B,  80,  35,  75
	MOVE G6C,  80,  35,  75

	MOVE G6A, 100,  76, 145,  93, 100
	MOVE G6D, 100,  76, 145,  93, 100
	MOVE G6B,  85,  70,  40
	MOVE G6C,  85,  70,  40

	MOVE G6A, 100,  76, 145,  93, 100
	MOVE G6D, 100,  76, 145,  93, 100
	MOVE G6B, 135,  45,  55
	MOVE G6C, 135,  45,  55

	MOVE G6A, 100,  76, 145,  93, 100
	MOVE G6D, 100,  76, 145,  93, 100
	MOVE G6B, 115,  25,  85
	MOVE G6C, 115,  25,  85
NEXT i
WAIT
GOSUB standard_pose
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

shoulder_shrug_bck:
count = 4 ' sets number of times routine is played out
'SPEED 4
FOR i = 1 TO count
	SPEED 4
	MOVE G6A, 100,  76, 145,  93, 100
	MOVE G6D, 100,  76, 145,  93, 100
	MOVE G6B, 132,  23,  81
	MOVE G6C, 132,  23,  81

	MOVE G6A, 100,  76, 145,  93, 100
	MOVE G6D, 100,  76, 145,  93, 100
	MOVE G6B, 140,  64,  25
	MOVE G6C, 140,  64,  25

	MOVE G6A, 100,  76, 145,  93, 100
	MOVE G6D, 100,  76, 145,  93, 100
	MOVE G6B,  70,  81,  30
	MOVE G6C,  70,  81,  30

GOSUB standard_pose

	WAIT
NEXT i
WAIT
GOSUB standard_pose
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

spread_legsL:
	SPEED 5
	MOVE G6A,  85,  71, 152,  91, 112, 100,
	MOVE G6D, 112,  76, 145,  93,  92, 100,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	MOVE G6C, 100,  40,  80,    ,    ,    ,	
	WAIT
	SPEED 7
	MOVE G6D, 110,  92, 124,  97,  93, 100,
	MOVE G6A,  76,  72, 160,  82, 128, 100,
	MOVE G6B, 100,  35,  90,    ,    ,    ,
	MOVE G6C, 100,  35,  90,    ,    ,    ,
	WAIT
	MOVE G6A,  93,  76, 145,  94, 109, 100,
	MOVE G6D,  93,  76, 145,  94, 109, 100,
	MOVE G6B, 100,  35,  90,    ,    ,    ,
	MOVE G6C, 100,  35,  90,    ,    ,    ,
	WAIT
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

combine_legsL:
	SPEED 7
	MOVE G6A, 110,  92, 124,  97,  93, 100,
	MOVE G6D,  76,  72, 160,  82, 128, 100,
	MOVE G6B, 100,  35,  90,    ,    ,    ,
	MOVE G6C, 100,  35,  90,    ,    ,    ,
	WAIT
	SPEED 5
	MOVE G6D,  86,  83, 135,  97, 114, 100,
	MOVE G6A, 113,  78, 145,  93,  93, 100,
	MOVE G6C,  90,  40,  80,    ,    ,    , 
	MOVE G6B, 100,  40,  80,    ,    ,    , 
	WAIT
	MOVE G6D,  85,  71, 152,  91, 112, 100,
	MOVE G6A, 112,  76, 145,  93,  92, 100,
	MOVE G6C, 100,  40,  80,    ,    ,    ,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	WAIT
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

spread_legsR:
	SPEED 5
	MOVE G6D,  85,  71, 152,  91, 112,  100
	MOVE G6A, 112,  76, 145,  93,  92, 100
	MOVE G6C, 100,  40,  80,  ,  ,  ,
	MOVE G6B, 100,  40,  80,  ,  ,  ,
	WAIT
	SPEED 7
	MOVE G6D,  86,  83, 135,  97, 114, 100,
	MOVE G6A, 113,  78, 145,  93,  93, 100,
	MOVE G6C,  90,  40,  80,    ,    ,    , 
	MOVE G6B, 100,  40,  80,    ,    ,    , 
	WAIT
	MOVE G6D,  85,  71, 152,  91, 112, 100,
	MOVE G6A, 112,  76, 145,  93,  92, 100,
	MOVE G6C, 100,  40,  80,    ,    ,    ,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	WAIT
RETURN		
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

combine_legsR:
	SPEED 7
	MOVE G6D,110,  92, 124,  97,  93, 100
	MOVE G6A, 76,  72, 160,  82, 128, 100
	MOVE G6B,100,  35,  90, , , ,
	MOVE G6C,100,  35,  90, , , ,
	WAIT
	SPEED 5
	MOVE G6A, 86,  83, 135,  97, 114, 100
	MOVE G6D,113,  78, 145,  93,  93, 100
	MOVE G6B, 90,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,
	WAIT
	MOVE G6A, 85,  71, 152,  91, 112, 100
	MOVE G6D,112,  76, 145,  93,  92, 100
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

leg_fwd_bck:

'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

peverse_thrust:


'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

arm_glideL:

'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

arm_glideR:

'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

peek_a_boo:
count = 4  'sets number of times routine is played out
GOSUB spread_legsL
DELAY 500
SPEED 7
'setup 
MOVE G6B,  75,  50,  66
MOVE G6C, 125,  55,  71
MOVE G6A,  75,  78, 144,  96, 126
MOVE G6D, 108, 102, 101, 110,  91
	WAIT
	DELAY 250
    WAIT
FOR i = 1 TO count
'arm shift
	SPEED 12
MOVE G6B,  75,  50,  66
MOVE G6C, 125,  55,  71
	SPEED 10
MOVE G6B,  75,  50,  66
MOVE G6C, 186,  15,  20
	WAIT
	DELAY 900
	WAIT
'peek
	SPEED 5
MOVE G6A, 108, 102, 101, 114,  91
MOVE G6D,  73,  81, 136,  99, 128
MOVE G6B,  75,  50,  66
MOVE G6C, 186,  81,  11
	WAIT
	DELAY 750
	WAIT
'arm shift
	SPEED 12
MOVE G6B, 125,  55,  71
MOVE G6C,  75,  50,  66
	SPEED 10
MOVE G6B, 186,  15,  20
MOVE G6C,  75,  50,  66
	WAIT
	DELAY 900
	WAIT
'peek
	SPEED 5
MOVE G6A,  74,  81, 136,  99, 128
MOVE G6D, 109, 102, 101, 114,  91
MOVE G6B, 186,  81,  11
MOVE G6C,  75,  50,  66
	WAIT
	DELAY 750
	WAIT
NEXT i
'return
	WAIT
	DELAY 500
	SPEED 7
GOSUB combine_legsR
	WAIT
GOSUB standard_pose
	WAIT
RETURN

'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

hip_gyrationsL:
count = 4  'sets number of times routine is played out
	GOSUB standard_pose
	WAIT
	SPEED 6
MOVE G6B, 100,  50,  80
MOVE G6C, 100,  50,  80
WAIT
FOR i = 1 TO count
	SPEED 2
MOVE G6D,  92,  83, 142,  91, 108
MOVE G6A, 108,  88, 132,  93,  93
MOVE G6C,  90,  38,  81
MOVE G6B,  89,  27,  81
WAIT
	SPEED 3
MOVE G6A, 108,  69, 134, 117,  93
MOVE G6D,  92,  67, 141, 113, 108
MOVE G6C, 131,  38,  81
MOVE G6B, 110,  27,  81
WAIT
	SPEED 2
MOVE G6A,  92,  67, 141, 113, 108
MOVE G6D, 108,  69, 134, 117,  93
MOVE G6B, 131,  38,  81
MOVE G6C, 110,  27,  81
WAIT
	SPEED 3
MOVE G6A,  92,  83, 142,  91, 108
MOVE G6D, 108,  88, 132,  93,  93
MOVE G6B,  90,  38,  81
MOVE G6C,  89,  27,  81
WAIT
NEXT i
	GOSUB standard_pose
	WAIT
RETURN

'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

hip_gyrationsR:
count = 4  'sets number of times routine is played out
	GOSUB standard_pose
	WAIT
	SPEED 6
MOVE G6B, 100,  50,  80
MOVE G6C, 100,  50,  80
WAIT
FOR i = 1 TO count
	SPEED 2
MOVE G6A,  92,  83, 142,  91, 108
MOVE G6D, 108,  88, 132,  93,  93
MOVE G6B,  90,  38,  81
MOVE G6C,  89,  27,  81
WAIT
	SPEED 3
MOVE G6A,  92,  67, 141, 113, 108
MOVE G6D, 108,  69, 134, 117,  93
MOVE G6B, 131,  38,  81
MOVE G6C, 110,  27,  81
	SPEED 2
WAIT
MOVE G6A, 108,  69, 134, 117,  93
MOVE G6D,  92,  67, 141, 113, 108
MOVE G6C, 131,  38,  81
MOVE G6B, 110,  27,  81
WAIT
	SPEED 3
MOVE G6D,  92,  83, 142,  91, 108
MOVE G6A, 108,  88, 132,  93,  93
MOVE G6C,  90,  38,  81
MOVE G6B,  89,  27,  81
WAIT
NEXT i
	GOSUB standard_pose
	WAIT
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]


arch_stretch:
count = 4  'sets number of times routine is played out
GOSUB spread_legsL
DELAY 500
FOR i = 1 TO count
	WAIT
	SPEED 12	
MOVE G6C, 152,  25,  52
	WAIT
MOVE G6C, 185,  11,  30
	WAIT
	SPEED 6
MOVE G6A, 113, 136,  53, 132,  84
MOVE G6D,  52,  79, 146,  95, 150
MOVE G6B,  96, 181, 166
MOVE G6C, 101,  83,  98
	WAIT
	DELAY 1000
	WAIT
	SPEED 8
MOVE G6A,  93,  76, 145,  94, 109
MOVE G6D,  93,  76, 145,  94, 109
MOVE G6B,  90, 183, 138
MOVE G6C,  90, 180, 137
	WAIT
	DELAY 1000
	WAIT
	SPEED 12	
MOVE G6B, 152,  25,  52
	WAIT
MOVE G6B, 185,  11,  30
	WAIT
	SPEED 6
MOVE G6A,  52,  79, 146,  95, 150
MOVE G6D, 113, 136,  53, 132,  84
MOVE G6B, 101,  83,  98
MOVE G6C,  96, 181, 166
	WAIT
	DELAY 1000
	WAIT
	SPEED 8
MOVE G6A,  93,  76, 145,  94, 109
MOVE G6D,  93,  76, 145,  94, 109
MOVE G6B,  90, 183, 138
MOVE G6C,  90, 180, 137
	WAIT
	DELAY 500
	WAIT
NEXT i
	WAIT
	SPEED 6
GOSUB combine_legsR
	WAIT
GOSUB standard_pose
	WAIT
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

'7:20

leg_glide:
count = 4  'sets number of times routine is played out

SPEED 2
MOVE G6A,  85,  71, 152,  91, 112
MOVE G6D, 112,  76, 145,  93,  92
MOVE G6B, 100,  41,  80
MOVE G6C, 100,  35,  80
WAIT
FOR i = 1 TO count
SPEED 4
MOVE G6A,  90, 120,  80, 118, 112
MOVE G6D, 113,  76, 145,  93,  92
MOVE G6B, 100,  41,  80
MOVE G6C, 100,  35,  80
WAIT
MOVE G6A,  90,  44, 138, 148, 112
MOVE G6D, 113,  76, 145,  86,  92
MOVE G6B,  40,  41,  80
MOVE G6C,  88,  35,  80
WAIT
DELAY 500
SPEED 6
MOVE G6A,  90, 120,  80, 118, 112
MOVE G6D, 113,  76, 145,  93,  92
MOVE G6B, 100,  41,  80
MOVE G6C, 100,  35,  80
WAIT
SPEED 4
MOVE G6A, 101, 111, 150,  35, 112
MOVE G6D, 113,  78, 145, 112,  92
MOVE G6B, 186,  41,  80
MOVE G6C, 120,  35,  80
WAIT
DELAY 500
SPEED 5
MOVE G6A,  90, 120,  80, 118, 112
MOVE G6D, 113,  76, 145,  93,  92
MOVE G6B, 100,  41,  80
MOVE G6C, 100,  35,  80
WAIT
NEXT i
SPEED 6
MOVE G6A,  85,  71, 152,  91, 112
MOVE G6D, 112,  76, 145,  93,  92
MOVE G6B, 100,  41,  80
MOVE G6C, 100,  35,  80
WAIT
SPEED 2
GOSUB standard_pose
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]
'9:50
fast_arms:
SPEED 6
GOSUB spread_legsL
DELAY 500
SPEED 12
MOVE G6B, 190, 100,  12
MOVE G6C, 186,  14,  96
count = 4
FOR i = 1 TO count
HIGHSPEED SETON
SPEED 15
WAIT
MOVE G6B, 190, 100,  12
MOVE G6C, 186,  14,  96
WAIT
DELAY 500
MOVE G6B, 186,  14,  96
MOVE G6C, 190, 100,  12
WAIT
DELAY 500
NEXT i
HIGHSPEED SETOFF
WAIT
'transition
SPEED 12
MOVE G6B, 184,  30,  14
MOVE G6C, 100, 100, 100
WAIT
DELAY 500

MOVE G6B, 184,  30,  14
MOVE G6C, 190,  10, 101
WAIT
'sync start
count = 4
FOR i = 1 TO count
SPEED 8
MOVE G6B, 190,  10, 100
MOVE G6C, 160,  22,  44
WAIT
SPEED 14
WAIT
MOVE G6B, 156,  18,  44
MOVE G6C, 188,  18,  34
WAIT
HIGHSPEED SETON
SPEED 10
WAIT
MOVE G6B, 100,  66, 166
MOVE G6C, 156,  20,  36
WAIT
SPEED 15
WAIT
MOVE G6B, 100, 101, 102
MOVE G6C, 126,  50,  36
WAIT
HIGHSPEED SETOFF
DELAY 1200
SPEED 12
WAIT
MOVE G6B, 100,  66, 166
MOVE G6C, 156,  20,  36
WAIT
SPEED 10
MOVE G6B, 184,  30,  14
MOVE G6C, 190,  10, 101
WAIT
DELAY 500
'REV
MOVE G6C, 190,  10, 100
MOVE G6B, 160,  22,  44
WAIT
SPEED 14
WAIT
MOVE G6C, 156,  18,  44
MOVE G6B, 188,  18,  34
WAIT
HIGHSPEED SETON
SPEED 10
WAIT
MOVE G6C, 100,  66, 166
MOVE G6B, 156,  20,  36
WAIT
SPEED 15
MOVE G6C, 100, 101, 102
MOVE G6B, 126,  50,  36
WAIT
HIGHSPEED SETOFF
DELAY 1200
SPEED 12
WAIT
MOVE G6C, 100,  66, 166
MOVE G6B, 156,  20,  36
WAIT
SPEED 10
MOVE G6C, 184,  30,  14
MOVE G6B, 190,  10, 101
WAIT
DELAY 500
NEXT i
HIGHSPEED SETOFF
'SPEED 6
'GOSUB combine_legsR
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]
fast_arms1:
SPEED 6
GOSUB spread_legsL
DELAY 500
MOVE G6B, 190, 100,  12
MOVE G6C, 186,  14,  96
WAIT
HIGHSPEED SETON
SPEED 14
WAIT
MOVE G6B, 190, 100,  12
MOVE G6C, 186,  14,  96
WAIT
DELAY 400
MOVE G6B, 186,  14,  96
MOVE G6C, 190, 100,  12
WAIT
DELAY 800
MOVE G6B, 190, 100,  12
MOVE G6C, 186,  14,  96
WAIT
DELAY 400
MOVE G6B, 186,  14,  96
MOVE G6C, 190, 100,  12
WAIT
DELAY 800
MOVE G6B, 190, 100,  12
MOVE G6C, 186,  14,  96
WAIT
DELAY 400
MOVE G6B, 186,  14,  96
MOVE G6C, 190, 100,  12
WAIT
DELAY 800
HIGHSPEED SETOFF
WAIT
count = 4
FOR i = 1 TO count
SPEED 13
MOVE G6B, 186,  14,  96
MOVE G6C, 190, 100,  12
WAIT
MOVE G6B, 159,  53,  36
MOVE G6C, 190,  42,  12
WAIT
HIGHSPEED SETON 
WAIT
SPEED 15
MOVE G6B, 184,  14,  22
MOVE G6C, 100, 100, 100
WAIT
HIGHSPEED SETOFF
DELAY 1200
WAIT
SPEED 15
MOVE G6C, 186,  14,  96
MOVE G6B, 190, 100,  12
WAIT
MOVE G6C, 159,  53,  36
MOVE G6B, 190,  42,  12
WAIT
HIGHSPEED SETON 
WAIT
SPEED 13
MOVE G6C, 184,  14,  22
MOVE G6B, 100, 100, 100
WAIT
HIGHSPEED SETOFF
DELAY 1200
WAIT
NEXT i
SPEED 6
GOSUB combine_legsR
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]
fast_arms2:
'SPEED 6
'GOSUB spread_legsL
'DELAY 500
SPEED 15
MOVE G6B, 190,  20,  88
MOVE G6C, 100,  55,  40
WAIT
count = 4
FOR i = 1 TO count
MOVE G6B, 150,  16,  52
MOVE G6C, 184,  24,  42
WAIT
HIGHSPEED SETON
SPEED 15
WAIT
MOVE G6B, 150,  40,  14
MOVE G6C, 100, 110, 100
WAIT
HIGHSPEED SETOFF
WAIT
DELAY 500
MOVE G6B, 150,  16,  52
MOVE G6C, 184,  24,  42
WAIT
MOVE G6B, 190,  20,  88
MOVE G6C, 100,  55,  40
WAIT
SPEED 15
MOVE G6C, 150,  16,  52
MOVE G6B, 184,  24,  42
WAIT
HIGHSPEED SETON
SPEED 15
WAIT
MOVE G6C, 150,  40,  14
MOVE G6B, 100, 110, 100
WAIT
HIGHSPEED SETOFF
WAIT
DELAY 500
MOVE G6C, 150,  16,  52
MOVE G6B, 184,  24,  42
WAIT
MOVE G6C, 190,  20,  88
MOVE G6B, 100,  55,  40
WAIT
NEXT i
SPEED 6
GOSUB combine_legsR
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]
arm_circles:
count = 3
'SPEED 6
'GOSUB spread_legsL
WAIT
DELAY 500
FOR i = 1 TO count
SPEED 10
MOVE G6A,  93,  76, 145,  94, 109
MOVE G6D,  93,  76, 145,  94, 109
MOVE G6B, 150,  35,  54
MOVE G6C, 150,  35,  54
WAIT
SPEED 15
MOVE G6A, 105,  99, 109, 110, 102
MOVE G6D,  82,  76, 145,  98, 114
MOVE G6B, 154,  16,  30
MOVE G6C,  44, 188, 110
WAIT
DELAY 500
SPEED 10
MOVE G6A,  93,  76, 145,  94, 109
MOVE G6D,  93,  76, 145,  94, 109
MOVE G6B, 150,  35,  54
MOVE G6C, 150,  35,  54
WAIT
SPEED 15
MOVE G6A,  82,  76, 145,  98, 114
MOVE G6D, 105,  99, 109, 104, 102
MOVE G6B,  44, 188, 110
MOVE G6C, 154,  16,  30
WAIT
DELAY 500
NEXT i 
SPEED 10
MOVE G6A,  93,  76, 145,  94, 109
MOVE G6D,  93,  76, 145,  94, 109
WAIT
'SPEED 6
'GOSUB combine_legsR
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]
rapid_cong:
count = 30
'SPEED 6
'GOSUB spread_legsL
SPEED 10
MOVE G6B, 190,  30,  30
MOVE G6C, 190,  30,  30
WAIT
SPEED 15
FOR i = 1 TO count
MOVE G6B, 190,  24,  10
MOVE G6C, 190,  24,  10
WAIT
MOVE G6B, 190,  34,  20
MOVE G6C, 190,  34,  20
WAIT
NEXT i
SPEED 8
MOVE G6B, 190,  50,  60
MOVE G6C, 190,  50,  60
WAIT
'SPEED 6
'GOSUB combine_legsR
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]
rapid_armout:
count = 10
'SPEED 6
'GOSUB spread_legsL
MOVE G6A,  93,  76, 145,  94, 109
MOVE G6D,  93,  76, 145,  94, 109
SPEED 15
FOR i = 1 TO count
MOVE G6B, 100,  54, 160
MOVE G6C, 100,  54, 160
WAIT
MOVE G6B, 100, 100, 100
MOVE G6C, 100, 100, 100
MOVE G6A, 101,  92, 116, 102, 100
MOVE G6D,  85,  85, 134,  96, 116
WAIT
MOVE G6B, 100,  54, 160
MOVE G6C, 100,  54, 160
WAIT
MOVE G6B, 100, 100, 100
MOVE G6C, 100, 100, 100
MOVE G6A,  86,  85, 134,  96, 116
MOVE G6D,  99,  92, 116, 102, 100
WAIT
NEXT i
WAIT
SPEED 6
MOVE G6A,  93,  76, 145,  94, 109
MOVE G6D,  93,  76, 145,  94, 109
WAIT
'SPEED 6
'GOSUB combine_legsR
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]
rapid_armfwd:
count = 10
'SPEED 6
'GOSUB spread_legsL
MOVE G6A,  93,  76, 145,  94, 109
MOVE G6D,  93,  76, 145,  94, 109
SPEED 15
FOR i = 1 TO count
MOVE G6B, 145,  26,  82
MOVE G6C, 190,  26,  82
WAIT
MOVE G6B, 190,  30,  76
MOVE G6C, 145,  30,  76
MOVE G6A, 101,  92, 116, 102, 100
MOVE G6D,  85,  85, 134,  96, 116
WAIT
MOVE G6B, 145,  26,  82
MOVE G6C, 190,  26,  82
WAIT
MOVE G6B, 190,  30,  76
MOVE G6C, 145,  30,  76
MOVE G6A,  86,  85, 134,  96, 116
MOVE G6D,  99,  92, 116, 102, 100
NEXT i 
WAIT
SPEED 6
MOVE G6A,  93,  76, 145,  94, 109
MOVE G6D,  93,  76, 145,  94, 109
WAIT
GOSUB combine_legsR
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

'17:36
bendover:
SPEED 6
GOSUB spread_legsL
DELAY 500
SPEED 10
'full bend
MOVE G6A,  90,  44, 160, 157, 117
MOVE G6D,  89,  44, 160, 157, 117
MOVE G6B, 160,  35,  76
MOVE G6C, 160,  35,  76
WAIT
'arms in
SPEED 14
MOVE G6B, 160,  25,  11
MOVE G6C, 160,  25,  11
WAIT
	count = 2 'R arm outs
'R arm out & bend up
	FOR i = 1 TO count
MOVE G6A,  90,  44, 160, 143, 115
MOVE G6D,  90,  44, 160, 143, 115
MOVE G6B, 161,  25,  13
MOVE G6C, 160,  93,  88
WAIT
'R arm return and bend over
SPEED 9
MOVE G6A,  90,  44, 160, 157, 117
MOVE G6D,  89,  44, 160, 157, 117
MOVE G6B, 160,  25,  11
MOVE G6C, 160,  25,  11
WAIT
	NEXT i
	count = 2 'L arm outs
'L arm out & bend up
	FOR i = 1 TO count
SPEED 14
MOVE G6A,  90,  44, 160, 143, 115
MOVE G6D,  90,  44, 160, 143, 115
MOVE G6C, 161,  25,  13
MOVE G6B, 160,  93,  88
WAIT
'L arm return and bend over
SPEED 9
MOVE G6A,  90,  44, 160, 157, 117
MOVE G6D,  89,  44, 160, 157, 117
MOVE G6C, 160,  25,  11
MOVE G6B, 160,  25,  11
WAIT
	NEXT i
	count = 4 'Both arms' outs
'Both arms out & bend up
	FOR i = 1 TO count
SPEED 14
MOVE G6A,  90,  44, 160, 143, 115
MOVE G6D,  90,  44, 160, 143, 115
MOVE G6C, 160,  93,  88
MOVE G6B, 160,  93,  88
WAIT
'Both arms return and bend over
SPEED 9
MOVE G6A,  90,  44, 160, 157, 117
MOVE G6D,  89,  44, 160, 157, 117
MOVE G6C, 160,  25,  11
MOVE G6B, 160,  25,  11
WAIT
	NEXT i 
'arms to side
SPEED 11
MOVE G6B, 160,  35,  76
MOVE G6C, 160,  35,  76
WAIT
'return to leg spread
	MOVE G6A,  93,  76, 145,  94, 109, 100,
	MOVE G6D,  93,  76, 145,  94, 109, 100,
	MOVE G6B, 100,  35,  90,    ,    ,    ,
	MOVE G6C, 100,  35,  90,    ,    ,    ,


	WAIT
	SPEED 6
GOSUB combine_legsR
	WAIT
GOSUB standard_pose
	WAIT
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]
leg_touch:
'	(left)
	SPEED 5
	MOVE G6A,  85,  71, 152,  91, 112, 100,
	MOVE G6D, 114,  76, 145,  93,  96, 100,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	MOVE G6C, 100,  40,  80,    ,    ,    ,	
	WAIT
	DELAY 500
count = 2
FOR i = 1 TO count
SPEED 5
MOVE G6D, 114,  76, 145,  93,  96
MOVE G6A,  85, 112,  55, 140, 112
MOVE G6C, 100,  90,  90
MOVE G6B, 182,  30,  30
WAIT
DELAY 500
SPEED 8
MOVE G6D, 114,  76, 145,  93,  96
MOVE G6A,  71,  69, 155,  90, 136
MOVE G6C, 100, 116, 116
MOVE G6B, 151,  44,  55
WAIT
DELAY 500
SPEED 6
MOVE G6D, 114,  76, 145,  93,  96
MOVE G6A,  85, 112,  55, 140, 112
MOVE G6C, 100,  90,  90
MOVE G6B, 182,  30,  30
WAIT
NEXT i
DELAY 500
	SPEED 5
	MOVE G6A, 85,  71, 152,  91, 112, 100
	MOVE G6D,114,  76, 145,  93,  92, 100
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
GOSUB standard_pose
	WAIT
	DELAY 400
'	(right)
	SPEED 5
	MOVE G6D,  85,  71, 152,  91, 112,  100
	MOVE G6A, 114,  76, 145,  93,  92, 100
	MOVE G6C, 100,  40,  80,  ,  ,  ,
	MOVE G6B, 100,  40,  80,  ,  ,  ,
	WAIT
	DELAY 500
count = 2
FOR i = 1 TO count
SPEED 5
MOVE G6A, 114,  76, 145,  93,  96
MOVE G6D,  85, 112,  55, 140, 112
MOVE G6B, 100,  90,  90
MOVE G6C, 182,  30,  30
WAIT
DELAY 500
SPEED 8
MOVE G6A, 114,  76, 145,  93,  96
MOVE G6D,  71,  69, 155,  90, 136
MOVE G6B, 100, 116, 116
MOVE G6C, 151,  44,  55
WAIT
DELAY 500
SPEED 6
MOVE G6A, 114,  76, 145,  93,  96
MOVE G6D,  85, 112,  55, 140, 112
MOVE G6B, 100,  90,  90
MOVE G6C, 182,  30,  30
DELAY 500
WAIT
NEXT i
WAIT
DELAY 500
	SPEED 5
	MOVE G6D, 85,  71, 152,  91, 112, 100
	MOVE G6A,114,  76, 145,  93,  92, 100
	MOVE G6C,100,  40,  80, , , ,
	MOVE G6B,100,  40,  80, , , ,	
	WAIT
GOSUB standard_pose
	WAIT
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

kneelingleglift:
SPEED 10
	SPEED 10
	MOVE G6A, 100, 155,  25, 140, 100, 100
	MOVE G6D, 100, 155,  25, 140, 100, 100
	MOVE G6B, 130,  50,  85, 100, 100, 100
	MOVE G6C, 130,  50,  85, 100,    , 100
	WAIT
	MOVE G6A,  60, 165,  25, 160, 145, 100
	MOVE G6D,  60, 165,  25, 160, 145, 100
	MOVE G6B, 150,  60,  90, 100, 100, 100
	MOVE G6C, 150,  60,  90, 100,    , 100
	WAIT
	MOVE G6A,  60, 165,  30, 165, 155, 100
	MOVE G6D,  60, 165,  30, 165, 155, 100
	MOVE G6B, 170,  10, 100, 100, 100, 100
	MOVE G6C, 170,  10, 100, 100,    , 100
	WAIT
	SPEED 3
	MOVE G6A,  75, 165,  55, 165, 155, 100
	MOVE G6D,  75, 165,  55, 165, 155, 100
	MOVE G6B, 185,  10, 100, 100, 100, 100
	MOVE G6C, 185,  10, 100, 100,    , 100
	WAIT
	SPEED 10
	MOVE G6A,  80, 155,  85, 150, 150, 100
	MOVE G6D,  80, 155,  85, 150, 150, 100
	MOVE G6B, 185,  40, 60,  100, 100, 100
	MOVE G6C, 185,  40, 60,  100,    , 100
	WAIT
MOVE G6A, 100, 166,  72, 158, 100
MOVE G6D, 100, 166,  72, 158, 100
MOVE G6B, 185,  90,  12
MOVE G6C, 185,  90,  12
WAIT
MOVE G6A, 100, 135, 121, 158, 100
MOVE G6D, 101, 165,  24, 152, 100
MOVE G6B, 190,  90,  12
MOVE G6C, 190,  90,  12
WAIT
count = 4
FOR i = 1 TO count
MOVE G6A, 100, 125, 134, 158, 100
MOVE G6D, 101,  14, 174,  38, 100
MOVE G6B, 190,  90,  12
MOVE G6C, 190,  90,  12
WAIT
MOVE G6A, 100, 135, 121, 158, 100
MOVE G6D, 101, 165,  24, 152, 100
MOVE G6B, 190,  90,  12
MOVE G6C, 190,  90,  12
WAIT
NEXT i
WAIT
MOVE G6D, 100, 166,  72, 158, 100
MOVE G6A, 100, 166,  72, 158, 100
MOVE G6B, 185,  90,  12
MOVE G6C, 185,  90,  12
WAIT
MOVE G6D, 100, 135, 121, 158, 100
MOVE G6A, 101, 165,  24, 152, 100
MOVE G6B, 190,  90,  12
MOVE G6C, 190,  90,  12
WAIT
count = 4
FOR i = 1 TO count
MOVE G6D, 100, 125, 134, 158, 100
MOVE G6A, 101,  14, 174,  38, 100
MOVE G6B, 190,  90,  12
MOVE G6C, 190,  90,  12
WAIT
MOVE G6D, 100, 135, 121, 158, 100
MOVE G6A, 101, 165,  24, 152, 100
MOVE G6B, 190,  90,  12
MOVE G6C, 190,  90,  12
WAIT
NEXT i
WAIT
MOVE G6D, 100, 166,  72, 158, 100
MOVE G6A, 100, 166,  72, 158, 100
WAIT
SPEED 10
	MOVE G6A,  80, 155,  85, 150, 150, 100
	MOVE G6D,  80, 155,  85, 150, 150, 100
	MOVE G6B, 185,  40, 60,  100, 100, 100
	MOVE G6C, 185,  40, 60,  100,    , 100
	WAIT
	MOVE G6A,  75, 165,  55, 165, 155, 100
	MOVE G6D,  75, 165,  55, 165, 155, 100
	MOVE G6B, 185,  10, 100, 100, 100, 100
	MOVE G6C, 185,  10, 100, 100,    , 100
	WAIT	
	MOVE G6A,  60, 165,  30, 165, 155, 100
	MOVE G6D,  60, 165,  30, 165, 155, 100
	MOVE G6B, 170,  10, 100, 100, 100, 100
	MOVE G6C, 170,  10, 100, 100,    , 100
	WAIT	
	MOVE G6A,  60, 165,  25, 160, 145, 100
	MOVE G6D,  60, 165,  25, 160, 145, 100
	MOVE G6B, 150,  60,  90, 100, 100, 100
	MOVE G6C, 150,  60,  90, 100,    , 100
	WAIT	
	MOVE G6A, 100, 155,  25, 140, 100, 100
	MOVE G6D, 100, 155,  25, 140, 100, 100
	MOVE G6B, 130,  50,  85, 100, 100, 100
	MOVE G6C, 130,  50,  85, 100,    , 100
	WAIT
	GOSUB standard_pose
	WAIT
RETURN

bridge_leglift:
SPEED 10
MOVE G6A, 101, 143,  24, 145, 100
MOVE G6D, 102, 143,  24, 145, 100
MOVE G6B, 50,  30,  82
MOVE G6C, 50,  30,  82
WAIT
SPEED 9
MOVE G6A, 103, 128,  42,  77,  99
MOVE G6D, 103, 128,  42,  77,  99
MOVE G6B,  10,  30,  80
MOVE G6C,  10,  30,  80
WAIT
MOVE G6A, 103, 112,  58,  55, 100
MOVE G6D, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
SPEED 8
MOVE G6A, 103, 130,  25,  70, 100
MOVE G6D, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
MOVE G6A, 103, 145,  25, 116, 100
MOVE G6D, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
count = 4
FOR i = 1 TO count
SPEED 6
MOVE G6A, 103,  10, 150,  90, 100
MOVE G6D, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
MOVE G6A, 103,  63, 150, 148, 100
MOVE G6D, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
NEXT i
WAIT
SPEED 8
MOVE G6A, 103, 145,  25, 116, 100
MOVE G6D, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
MOVE G6A, 103, 130,  25,  70, 100
MOVE G6D, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
MOVE G6A, 103, 112,  58,  55, 100
MOVE G6D, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT

MOVE G6D, 103, 130,  25,  70, 100
MOVE G6A, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
MOVE G6D, 103, 145,  25, 116, 100
MOVE G6A, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
count = 4
FOR i = 1 TO count
SPEED 6
MOVE G6D, 103,  10, 150,  90, 100
MOVE G6A, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
MOVE G6D, 103,  63, 150, 148, 100
MOVE G6A, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
NEXT i
WAIT
SPEED 8
MOVE G6D, 103, 145,  25, 116, 100
MOVE G6A, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
MOVE G6D, 103, 130,  25,  70, 100
MOVE G6A, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
MOVE G6D, 103, 112,  58,  55, 100
MOVE G6A, 103, 112,  58,  57, 100
MOVE G6B,  10,  80,  30
MOVE G6C,  10,  80,  30
WAIT
DELAY 1000
RETURN


crunches:
SPEED 8
MOVE G6A, 103,  25, 120,  82, 100
MOVE G6D, 103,  25, 120,  82, 100
MOVE G6B,  12,  90,  30
MOVE G6C,  12,  90,  30
WAIT
MOVE G6A, 103,  12, 105, 117, 100
MOVE G6D, 103,  12, 105, 117, 100
MOVE G6B,  13, 109,  55
MOVE G6C,  19, 112,  53
WAIT
MOVE G6A, 100,  12, 142, 144, 100
MOVE G6D, 100,  12, 142, 144, 100
MOVE G6B, 150,  11, 100
MOVE G6C, 150,  11, 100
WAIT
count = 4
FOR i = 1 TO count
SPEED 7
MOVE G6A, 101,  11, 142,  97, 100
MOVE G6D, 101,  11, 142,  97, 100
MOVE G6B, 188,  20,  90
MOVE G6C, 188,  20,  90
WAIT
DELAY 500
MOVE G6A, 101,  10, 148, 138, 100
MOVE G6D, 101,  10, 148, 138, 100
MOVE G6B, 160,  10,  80
MOVE G6C, 160,  10,  80
WAIT
DELAY 250
NEXT i 
SPEED 8
MOVE G6A, 103,  12, 105, 117, 100
MOVE G6D, 103,  12, 105, 117, 100
MOVE G6B, 150,  11, 100
MOVE G6C, 150,  11, 100
WAIT
DELAY 500
RETURN

lay_leglift:
SPEED 7
MOVE G6A, 103,  40,  75,  99, 100
MOVE G6D, 103,  40,  75,  99, 100
MOVE G6B, 150, 120, 100
MOVE G6C, 150, 120, 100
WAIT
MOVE G6A, 103,  38,  50, 136, 100
MOVE G6D, 103,  40,  75,  99, 100
MOVE G6B, 150, 120, 100
MOVE G6C, 150, 120, 100
WAIT
count = 4
SPEED 10
FOR i = 1 TO count
MOVE G6A, 103,  12, 126, 155, 100
MOVE G6D, 103,  40,  75,  99, 100
WAIT
MOVE G6A, 103,  12, 188, 156, 100
MOVE G6D, 103,  40,  75,  99, 100
WAIT
MOVE G6A, 103,  12, 126, 155, 100
MOVE G6D, 103,  40,  75,  99, 100
WAIT
MOVE G6A, 103,  38,  50, 136, 100
MOVE G6D, 103,  40,  75,  99, 100
WAIT
NEXT i 
WAIT
MOVE G6A, 103,  40,  75,  99, 100
MOVE G6D, 103,  40,  75,  99, 100
WAIT

MOVE G6D, 103,  38,  50, 136, 100
MOVE G6A, 103,  40,  75,  99, 100
MOVE G6B, 150, 120, 100
MOVE G6C, 150, 120, 100
WAIT
count = 4
SPEED 10
FOR i = 1 TO count
MOVE G6D, 103,  12, 126, 155, 100
MOVE G6A, 103,  40,  75,  99, 100
WAIT
MOVE G6D, 103,  12, 188, 156, 100
MOVE G6A, 103,  40,  75,  99, 100
WAIT
MOVE G6D, 103,  12, 126, 155, 100
MOVE G6A, 103,  40,  75,  99, 100
WAIT
MOVE G6D, 103,  38,  50, 136, 100
MOVE G6A, 103,  40,  75,  99, 100
WAIT
NEXT i 
WAIT
MOVE G6D, 103,  40,  75,  99, 100
MOVE G6A, 103,  40,  75,  99, 100
WAIT
MOVE G6A, 100, 130, 120,  80, 110, 100
MOVE G6D, 100, 130, 120,  80, 110, 100
MOVE G6B, 130, 160,  10, 100, 100, 100
MOVE G6C, 130, 160,  10, 100,    , 100
WAIT
	SPEED 10
	
	MOVE G6A,100,  10, 100, 115, 100, 100
	MOVE G6D,100,  10, 100, 115, 100, 100
	MOVE G6B,100, 130,  10, 100, 100, 100
	MOVE G6C,100, 130,  10, 100,    , 100
	WAIT

	MOVE G6A,100,  10,  83, 140, 100, 100
	MOVE G6D,100,  10,  83, 140, 100, 100
	MOVE G6B, 20, 130,  10, 100, 100, 100
	MOVE G6C, 20, 130,  10, 100,    , 100
	WAIT

	MOVE G6A,100, 126,  60,  50, 100, 100
	MOVE G6D,100, 126,  60,  50, 100, 100
	MOVE G6B, 20,  30,  90, 100, 100, 100
	MOVE G6C, 20,  30,  90, 100,    , 100
	WAIT
	
	MOVE G6A,100, 165,  70,  15, 100, 100
	MOVE G6D,100, 165,  70,  15, 100, 100
	MOVE G6B, 30,  20,  95, 100, 100, 100
	MOVE G6C, 30,  20,  95, 100,    , 100
	WAIT
	
	MOVE G6A,100, 165,  40, 100, 100, 100
	MOVE G6D,100, 165,  40, 100, 100, 100
	MOVE G6B,110,  70,  50, 100, 100, 100
	MOVE G6C,110,  70,  50, 100,    , 100
	WAIT
	
	GOSUB standard_pose
	RETURN

'================================================
' Library moves (generated below this line by gen_bas.py --into: don't edit them here)
'================================================
' begin_pushup: owner; simulated; balance check floor -31 mm; goes to the floor
mv_begin_pushup:
	SPEED 10
	MOVE G6A,  97, 156,  26, 130, 102,
	MOVE G6D,  97, 161,  27, 128, 104,
	MOVE G6B, 100,  96,  99, 100, 100, 100
	MOVE G6C, 100, 102,  98, 100,, 100
	WAIT
	MOVE G6A,  98, 161,  26, 160, 103, 100
	MOVE G6D,  99, 158,  27, 157, 102, 100
	MOVE G6B, 180,  17,  98,,,
	MOVE G6C, 177,  20,  91,,,
	WAIT
	MOVE G6A, 100, 163,  60, 154, 102,
	MOVE G6D, 100, 164,  63, 148, 100,
	MOVE G6B, 180,  17,  98,,,
	MOVE G6C, 177,  20,  91,,,
	WAIT
	MOVE G6A, 100,  61, 157,  74, 105,
	MOVE G6D, 100,  61, 167,  68,  99,
	WAIT
	RETURN
