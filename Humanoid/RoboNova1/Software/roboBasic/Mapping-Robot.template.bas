' Mapping-Robot.bas: the robot side of mapping (stages 10-12, Route, Map and Find, on its sensor variants).
' Speaks: letters (Software/Links/dialects/letters.md: one letter in, report lines out, D when done)
' Needs: live, distance (a live link to be told each move, a distance sensor to report; proposal 0080, step E5)
' The PC or phone sends one letter per command over Bluetooth (ERX, 4800 baud); the robot
' runs that library move and reports what it senses, one line each (ETX). Protocol:
' Software/Mapping/rnmap/protocol.py. You can drive it from any Bluetooth serial terminal:
'   W forward   S back   A turn left   D turn right   Q step left   E step right
'   P stand     R scan only   U get up   X servos off   ? sensor info
'   Z / C       turn left / right with SwivelHips (only if HAS_YAW = 1)
' Replies: "M <letter>" move done, "B" blocked (didn't walk: something within ~15 cm),
' "A <angle> <raw>" distance reading, "T <raw>" tilt, "F" fallen, "V <raw>" battery,
' "D" ready for the next letter.
' Safety on the robot, whatever the PC sends: it won't walk forward into something close;
' while it's down it only obeys U (get up), R, X and ?; the IR remote's Power key switches
' the servos off.
'
' GENERATED: Mapping-Robot.bas = this template + the library moves it uses
' (Simulation/moves/gen_bas.py --into). Edit the template, then regenerate.
' Compiled in roboBASIC v2.72 before the SwivelHips commands (Z, C, HAS_YAW) were added: compile again.
' Moves: the project's own (design_moves.py, Decision 0027).
'================================================

DIM Cmd AS BYTE		' letter received
DIM V AS BYTE		' number to send
DIM D AS BYTE		' one digit / character
DIM Front AS BYTE	' distance sensor reading (raw AD)
DIM Raw AS BYTE
DIM Pan AS BYTE		' pan servo position
DIM K AS BYTE
DIM Blk AS BYTE		' 1 = blocked ahead
DIM TiltVal AS BYTE
DIM IsDown AS BYTE
DIM A AS BYTE

' ---- settings: match your robot --------------------------------
CONST SENSOR = 1	' distance sensor: 1 = MaxSonar EZ1, 2 = Sharp GP2D12, 3 = Sharp GP2Y0A02
CONST DIST_PORT = 3	' its AD port (this robot: the chest sonar is on AD3)
CONST STOP_RAW = 3	' sonar: below this = blocked (about 5 cm per count: 3 = ~15 cm)
CONST STOP_IR = 44	' Sharp: ABOVE this = blocked (Sharp readings rise as things get closer)
CONST HAS_PAN = 0	' 1 = the sensor is on a pan servo (sweeps -60 to +60 degrees, 7 readings)
CONST PAN_CH = 10	' the pan servo's channel (a spare one: 10, 11 or 17)
CONST HAS_TILT = 1	' tilt sensor fitted
CONST HAS_YAW = 0	' 1 = SwivelHips fitted: hip-yaw servos on ch 5 and 23 (the power-hips variant)
CONST HAS_LOW = 0	' 1 = two low Sharp GP2Y0A41 (4-30 cm), 25 deg left and right (the low-sensors variant)
CONST LOW_PORT_L = 4	' their AD ports (spare ones on this robot: check with the probe)
CONST LOW_PORT_R = 5
CONST TILT_PORT = 0
CONST TILT_MIN = 30	' below: lying on its front (Owner-Safe-Start's values)
CONST TILT_MAX = 180	' above: lying on its back
CONST BATT_PORT = 6	' battery voltage (volts = 10 x value / 256)

PTP SETON
PTP ALLON
DIR G6A,1,0,0,1,0,0
DIR G6B,1,1,1,1,1,1
DIR G6C,0,0,0,0,0,0
DIR G6D,0,1,1,0,1,0

'================================================
power_on:
TEMPO 230
LCDINIT
PRINT &HFE,&H01
PRINT "Mapping robot"
PRINT &HFE,&HC0
PRINT "Hold me upright"
MUSIC "CEG"
FOR K = 1 TO 5
	MUSIC "C"
	DELAY 1000
NEXT K
' read where every servo is before switching on (ch 16, the dart trigger, stays off)
IF HAS_YAW = 1 THEN
	GETMOTORSET G24,1,1,1,1,1,1,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,1,1
ELSE
	GETMOTORSET G24,1,1,1,1,1,0,1,1,1,1,0,0,1,1,1,1,0,0,1,1,1,1,1,0
ENDIF
DELAY 500
SPEED 5
MOTOR G6A
MOTOR G6B
MOTOR G6D
MOTOR 12
MOTOR 13
MOTOR 14
MOTOR 15
IF HAS_PAN = 1 THEN
	MOTOR PAN_CH
	SERVO PAN_CH, 100
ENDIF
DELAY 500
GOSUB mv_standard_pose
IsDown = 0
PRINT &HFE,&H01
PRINT "Ready: waiting"
MUSIC "CDE"
GOSUB send_header
GOTO report

'================================================
main_loop:
	A = REMOCON(1)
	IF A = 16 THEN GOTO servos_off		' IR remote Power key
	ERX 4800, Cmd, main_loop		' nothing received yet: keep waiting
	IF Cmd = 63 THEN			' ?
		GOSUB send_header
		GOTO main_loop
	ENDIF
	IF Cmd = 88 THEN GOTO servos_off	' X
	IF Cmd = 82 THEN GOTO report		' R
	IF Cmd = 85 THEN GOTO get_up		' U
	IF IsDown = 1 THEN GOTO report		' down: nothing else until it gets up
	IF Cmd = 87 THEN GOTO c_forward		' W
	IF Cmd = 83 THEN GOTO c_back		' S
	IF Cmd = 65 THEN GOTO c_left		' A
	IF Cmd = 68 THEN GOTO c_right		' D
	IF Cmd = 81 THEN GOTO c_shift_left	' Q
	IF Cmd = 69 THEN GOTO c_shift_right	' E
	IF Cmd = 80 THEN GOTO c_stand		' P
	IF Cmd = 74 THEN GOTO c_jump		' J (no blocked check: it's for going over)
	IF Cmd = 90 THEN GOTO c_yaw_left	' Z
	IF Cmd = 67 THEN GOTO c_yaw_right	' C
	GOTO main_loop				' anything else (CR, LF...): ignore

c_forward:
	GOSUB read_front
	GOSUB check_blocked
	IF Blk = 1 THEN GOTO c_blocked
	GOSUB mv_forward_walk
	GOTO c_done
c_blocked:
	MUSIC "C"
	GOSUB send_move
	ETX 4800, 66				' B
	GOSUB send_eol
	GOTO report
c_back:
	GOSUB mv_backward_walk
	GOTO c_done
c_left:
	GOSUB mv_left_turn
	GOTO c_done
c_right:
	GOSUB mv_right_turn
	GOTO c_done
c_shift_left:
	GOSUB mv_left_shift
	GOTO c_done
c_shift_right:
	GOSUB mv_right_shift
	GOTO c_done
c_jump:					' impractical for now: it falls in the physics simulation
	GOSUB mv_jump_forward
	GOTO c_done
c_yaw_left:
	IF HAS_YAW = 0 THEN GOTO report	' no SwivelHips: no move (the reply has no M line)
	GOSUB mv_yaw_left
	GOTO c_done
c_yaw_right:
	IF HAS_YAW = 0 THEN GOTO report
	GOSUB mv_yaw_right
	GOTO c_done
c_stand:
	SPEED 5
	GOSUB mv_standard_pose
	GOTO c_done
get_up:
	GOSUB read_tilt
	IF IsDown = 0 THEN GOTO c_stand
	PRINT &HFE,&H01
	PRINT "Getting up"
	IF TiltVal < TILT_MIN THEN
		GOSUB mv_forward_standup
	ELSE
		GOSUB mv_backward_standup	' fine with the LCD backpack too (physics: Simulation/physics)
	ENDIF
	SPEED 5
	GOSUB mv_standard_pose
c_done:
	GOSUB send_move

' after every command: readings, tilt, battery, then D
report:
	GOSUB scan
	IF HAS_LOW = 1 THEN GOSUB scan_low
	GOSUB read_tilt
	IF HAS_TILT = 1 THEN
		ETX 4800, 84			' T
		ETX 4800, 32
		V = TiltVal
		GOSUB send_num
		GOSUB send_eol
	ENDIF
	IF IsDown = 1 THEN
		MUSIC "FEDC"
		ETX 4800, 70			' F
		GOSUB send_eol
	ENDIF
	ETX 4800, 86				' V
	ETX 4800, 32
	V = AD(BATT_PORT)
	GOSUB send_num
	GOSUB send_eol
	ETX 4800, 68				' D
	GOSUB send_eol
	GOTO main_loop

servos_off:
	MOTOROFF G24
	PRINT &HFE,&H01
	PRINT "Servos off"
	PRINT &HFE,&HC0
	PRINT "P = start again"
	MUSIC "FEDC"
off_wait:
	ERX 4800, Cmd, off_wait
	IF Cmd = 80 THEN GOTO power_on
	GOTO off_wait

'================================================
' Sensors
read_front:				' average of two (half + half: odd values lose 1)
	Front = AD(DIST_PORT)
	DELAY 20
	Raw = AD(DIST_PORT)
	Front = Front / 2
	Raw = Raw / 2
	Front = Front + Raw
	RETURN

check_blocked:
	Blk = 0
	IF SENSOR = 1 AND Front < STOP_RAW THEN Blk = 1
	IF SENSOR > 1 AND Front > STOP_IR THEN Blk = 1
	RETURN

read_tilt:
	IsDown = 0
	IF HAS_TILT = 0 THEN RETURN
	TiltVal = AD(TILT_PORT)
	IF TiltVal > 250 THEN RETURN		' 255: not plugged in
	IF TiltVal < TILT_MIN THEN IsDown = 1
	IF TiltVal > TILT_MAX THEN IsDown = 1
	RETURN

' one reading straight ahead, or a sweep of 7 on the pan servo
scan:
	IF HAS_PAN = 1 THEN GOTO scan_pan
	GOSUB read_front
	ETX 4800, 65				' A 0 <raw>
	ETX 4800, 32
	ETX 4800, 48
	ETX 4800, 32
	V = Front
	GOSUB send_num
	GOSUB send_eol
	RETURN
scan_low:				' K -25 <raw> and K 25 <raw>: the two low Sharps
	ETX 4800, 75				' K
	ETX 4800, 32
	ETX 4800, 45				' -
	ETX 4800, 50
	ETX 4800, 53
	ETX 4800, 32
	V = AD(LOW_PORT_L)
	GOSUB send_num
	GOSUB send_eol
	ETX 4800, 75
	ETX 4800, 32
	ETX 4800, 50
	ETX 4800, 53
	ETX 4800, 32
	V = AD(LOW_PORT_R)
	GOSUB send_num
	GOSUB send_eol
	RETURN
scan_pan:
	FOR K = 0 TO 6
		Pan = K * 20
		Pan = Pan + 40
		SERVO PAN_CH, Pan
		DELAY 300
		GOSUB read_front
		ETX 4800, 65			' A <angle> <raw>
		ETX 4800, 32
		IF Pan < 100 THEN
			ETX 4800, 45		' minus sign
			V = 100 - Pan
		ELSE
			V = Pan - 100
		ENDIF
		GOSUB send_num
		ETX 4800, 32
		V = Front
		GOSUB send_num
		GOSUB send_eol
	NEXT K
	SERVO PAN_CH, 100
	RETURN

'================================================
' Sending text, one character code at a time (ETX sends one byte).
' No brackets or precedence in roboBASIC: every sum is worked left to right. Keep to ONE
' operation per line, here and everywhere: the PC test (Software/test_robot_program.py)
' only matches the robot's arithmetic when you do.
send_num:					' V (0-255) as decimal digits
	IF V > 99 THEN
		D = V / 100
		D = D + 48
		ETX 4800, D
	ENDIF
	IF V > 9 THEN
		D = V / 10
		D = D MOD 10
		D = D + 48
		ETX 4800, D
	ENDIF
	D = V MOD 10
	D = D + 48
	ETX 4800, D
	RETURN

send_eol:
	ETX 4800, 13
	ETX 4800, 10
	RETURN

send_move:					' M <letter>
	ETX 4800, 77
	ETX 4800, 32
	ETX 4800, Cmd
	GOSUB send_eol
	RETURN

send_header:					' S2 <low sensor> (if fitted), then S <sensor model>
	IF HAS_LOW = 1 THEN			' S2 GP2Y0A41
		ETX 4800, 83
		ETX 4800, 50
		ETX 4800, 32
		ETX 4800, 71
		ETX 4800, 80
		ETX 4800, 50
		ETX 4800, 89
		ETX 4800, 48
		ETX 4800, 65
		ETX 4800, 52
		ETX 4800, 49
		GOSUB send_eol
	ENDIF
	ETX 4800, 83
	ETX 4800, 32
	IF SENSOR = 1 THEN			' EZ1
		ETX 4800, 69
		ETX 4800, 90
		ETX 4800, 49
	ELSEIF SENSOR = 2 THEN			' GP2D12
		ETX 4800, 71
		ETX 4800, 80
		ETX 4800, 50
		ETX 4800, 68
		ETX 4800, 49
		ETX 4800, 50
	ELSE					' GP2Y0A02
		ETX 4800, 71
		ETX 4800, 80
		ETX 4800, 50
		ETX 4800, 89
		ETX 4800, 48
		ETX 4800, 65
		ETX 4800, 48
		ETX 4800, 50
	ENDIF
	GOSUB send_eol
	RETURN

'================================================
' Library moves (generated below this line: don't edit them here)
'@LIBRARY_MOVES@
