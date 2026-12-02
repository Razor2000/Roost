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


'== motor start position read ===================
TEMPO 230
MUSIC "CDE"
LCDINIT
'GETMOTORSET G24,1,1,1,1,1,0,1,1,1,0,0,0,1,1,1,1,0,0,1,1,1,1,1,0
GETMOTORSET G24,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0

'== other startup routines
PRINT &HFE,&H01
PRINT "I've come to drink your brains.."

'== motor power on  =============================
SPEED 5
MOTOR G24	
GOSUB standard_pose


'================================================
MAIN:
'GOSUB robot_voltage
GOSUB robot_tilt


'------------------------------------
'Sonar Test 
IF SonarTest > 0 THEN
'0=Tilt
'1=Distance Offset
'2=Light
'3=Distance Centre

	DIM distanceMain AS BYTE
	DIM distanceOffset AS BYTE
	
	distanceMain = 0
	distanceOffset = 0
	
	distanceMain = AD(3)
	distanceOffset = AD(1)
	
	'MUSIC "E"
	
	PRINT &HFE,&H01
	
	PRINT &HFE,&H80	
	PRINT "LONG= "
	PRINT FORMAT(distanceMain,DEC)
	PRINT &HFE,&HC0
	PRINT "SHORT= "
	PRINT FORMAT(distanceOffset,DEC)
		
		
	' Choice Logic
	IF distanceMain < 10 THEN 'Stop and look
		
		'Look right take mesurement
		GOSUB right_turn
		distanceMain = AD(3)
		distanceOffset = AD(1)
		
		'Decide if its OK and move
		IF distanceMain >= 10 THEN
			GOSUB forward_walk
		ELSE
		
			'Else Look left and take mesurement
			GOSUB left_turn
			GOSUB left_turn
			distanceMain = AD(3)
			distanceOffset = AD(1)
		
			'Decide if its OK and move
			IF distanceMain >= 10 THEN
				GOSUB forward_walk
			ELSE
				'Else Turn around
				GOSUB left_turn
				GOSUB left_turn
			ENDIF
		ENDIF
	ELSE
	'Else Lets move forward
		GOSUB forward_walk
	ENDIF
		
	'DELAY 1000
	
	'MUSIC "C"
	WAIT
ENDIF

'-----------------------------
IF RR = 0 THEN GOTO MAIN1

ON RR GOTO MAIN,K1,K2,K3,K4,K5,K6,K7,K8,K9,K10,K11,K12,K13,K14,K15,K16,K17,K18,K19,K20,K21,K22,K23,K24,K25,K26,K27,K28,K29,K30,K31,K32
GOTO main_exit

'-----------------------------
'REMOCON Remote
MAIN1:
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
k1:
	GOSUB dart_aim 'grab 'jump 'kungfu_routine 'smash 'pushup 'bow_pose 'wave
	'GOSUB standard_pose
	GOTO main_exit
	
'rapid_cong rapid_armout rapid_armfwd 

k2: 'rapid_armout 'hans_up
	IF SonarTest > 0 THEN
		SonarTest = 0 
	ELSE
		SonarTest = 1
	ENDIF
'	DELAY 500
'	GOSUB standard_pose
	GOTO main_exit
k3:
	GOSUB dart_load 'rapid_armfwd 'sit_down_pose
	DELAY 1000
	GOSUB standard_pose
	GOTO main_exit
k4:
	GOSUB sit_hans_up
	DELAY 1000
	GOSUB standard_pose
	GOTO main_exit
k5:
	GOSUB foot_up
	GOSUB standard_pose
	GOTO main_exit
k6:
	GOSUB body_move
	GOSUB standard_pose
	GOTO main_exit
k7:
	GOSUB wing_move
	GOSUB standard_pose
	GOTO main_exit
k8:
	GOSUB right_shoot
	GOSUB standard_pose
	DELAY 500
	GOSUB left_shoot
	GOSUB standard_pose	
	DELAY 500
	GOTO main_exit
k9:
	SPEED 8
	GOSUB handstanding
	DELAY 1000
	SPEED 6
	GOSUB standard_pose
	GOTO main_exit
k10:
	GOSUB fast_walk
	GOSUB standard_pose
	GOTO main_exit
k11:					' ^ 1
	GOSUB forward_walk
	GOSUB standard_pose
	GOTO main_exit	
k12:					' _ 1
	GOSUB backward_walk
	GOSUB standard_pose
	GOTO main_exit
k13:					' > 1
	SPEED 8
	GOSUB right_shift
	SPEED 6
	GOSUB standard_pose
	GOTO main_exit
k14:					' < 1
	SPEED 8
	GOSUB left_shift
	SPEED 6
	GOSUB standard_pose
	GOTO main_exit
k15:					' A
	GOSUB left_attack
	GOSUB standard_pose
	GOTO main_exit
k16:	
	GOSUB sit_down_pose16
	GOTO main_exit 
	
k17:					' C
	GOSUB left_forward
	GOSUB standard_pose
	GOTO main_exit
k18:					' E
	TEMPO 230
	MUSIC "C"					
	GOTO main_exit
k19:					' P2
	GOSUB backward_standup
	GOSUB standard_pose
	GOTO main_exit
k20:					' B	
	GOSUB right_attack
	GOSUB standard_pose
	GOTO main_exit
k21:					' ^ 2
	GOSUB forward_tumbling
	GOSUB standard_pose	
	GOTO main_exit	
k22:					' *	
	GOSUB left_turn
	GOSUB standard_pose
	GOTO main_exit
k23:					' F
	TEMPO 230
	MUSIC "D"					
	GOTO main_exit
k24:					' #
	GOSUB right_turn
	GOSUB standard_pose	
	GOTO main_exit
k25:					' P1
	GOSUB forward_standup
	GOSUB standard_pose
	GOTO main_exit
k26:					' [] 1	
	GOSUB sit_down_pose26
	GOTO main_exit
k27:					' D
	GOSUB right_forward
	GOSUB standard_pose
	GOTO main_exit	
k28:					' < 2
	GOSUB left_tumbling
	SPEED 10
	GOSUB standard_pose
	GOTO main_exit		
k29:					' [] 2
	GOSUB forward_punch
	SPEED 10
	GOSUB standard_pose
	GOTO main_exit	
k30:					' > 2
	GOSUB righ_tumbling
	SPEED 10
	GOSUB standard_pose
	GOTO main_exit
k31:					' _ 2
	GOSUB back_tumbling
	SPEED 10
	GOSUB standard_pose
	GOTO main_exit
k32:					' G
	TEMPO 230
	MUSIC "E"					
	GOTO main_exit
'================================================
robot_voltage:						' [ 10 x Value / 256 = Voltage]
	DIM v AS BYTE

	A = AD(6)
	
	IF A < 148 THEN 				' 5.8v
	
	FOR v = 0 TO 2
	OUT 52,1
	DELAY 200
	OUT 52,0
	DELAY 200
	NEXT v
	ENDIF		

	PRINT &HFE,&H01
	PRINT "Low Voltage"

	RETURN
'================================================
robot_tilt:	
	A = AD(0)
	IF A > 250 THEN RETURN
	  
	IF A < 30 THEN GOTO tilt_low
	IF A > 180 THEN GOTO tilt_high
	
	RETURN
tilt_low:
	TEMPO 230
	MUSIC "C"
	PRINT &HFE,&H01
	PRINT "Forward Standup"
	
	GOTO forward_standup

	RETURN
tilt_high:	
	TEMPO 230
	MUSIC "E"
	PRINT &HFE,&H01
	PRINT "Backward Standup"
	
	GOTO backward_standup

	RETURN
	
'================================================
sit_down_pose16:
	IF A16 = 0 THEN GOTO standard_pose16
	A16 = 0
	SPEED 10
	MOVE G6A, 100, 151,  23, 140, 101, 100
	MOVE G6D, 100, 151,  23, 140, 101, 100
	MOVE G6B, 100,  30,  80, 100, 100, 100
	MOVE G6C, 100,  30,  80, 100, 100, 100	
	WAIT
'== motor power off  ============================
	MOTOROFF G24
	TEMPO 230
	MUSIC "FEDC"
	RETURN
'================================================
standard_pose16:
	TEMPO 230
	MUSIC "CDE"
	GETMOTORSET G24,1,1,1,1,1,0,1,1,1,0,0,0,1,1,1,0,0,0,1,1,1,1,1,0
'== motor power on  =============================
	MOTOR G24
	A16 = 1
'================================================
	SPEED 10
	GOSUB standard_pose
	RETURN
'================================================
'================================================
bow_pose:
	MOVE G6A, 100,  58, 135, 160, 100, 100 
	MOVE G6D, 100,  58, 135, 160, 100, 100
	MOVE G6B, 100,  30,  80,  ,  ,  ,
	MOVE G6C, 100,  30,  80,  ,  ,  , 
	WAIT
	DELAY 1000
	RETURN
'================================================
standard_pose:
	MOVE G6A, 100,  76, 145,  93, , 
	MOVE G6D, 100,  76, 145,  93, , 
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
	MOVE G6C, 100,  30,  80, 100, 100, 100	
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
	MOVE G6A,  85,  71, 152,  91, 112,  60,
	MOVE G6D, 112,  76, 145,  93,  92,  60,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	MOVE G6C, 100,  40,  80,    ,    ,    ,	
	WAIT   
	MOVE G6A,  90,  98, 105, 115, 115,  60,
	MOVE G6D, 116,  74, 145,  98,  93,  60,
	MOVE G6B, 100,  95, 100, 100, 100, 100,
	MOVE G6C, 100, 105, 100, 100, 100, 100,
	WAIT
	MOVE G6A, 100, 151,  23, 140, 115, 100,
	WAIT
	DELAY 1000
	MOVE G6A,  85,  71, 152,  91, 112,  60,
	MOVE G6D, 112,  76, 145,  93,  92,  60,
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
	MOVE G6D,110,  92, 124,  97,  93,  70
	MOVE G6A, 76,  72, 160,  82, 128,  70
	MOVE G6B,100,  35,  90, , , ,
	MOVE G6C,100,  35,  90, , , ,
	WAIT
	RETURN
'================================================
body_move1:
	MOVE G6A, 85,  71, 152,  91, 112, 60
	MOVE G6D,112,  76, 145,  93,  92, 60
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
	RETURN
'================================================
'================================================
wing_move:
	DIM i AS BYTE
	SPEED 5
	
	MOVE G6A, 85,  71, 152,  91, 112,  60
	MOVE G6D,112,  76, 145,  93,  92,  60
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
	
	MOVE G6A, 90,  98, 105, 115, 115,  60
	MOVE G6D,116,  74, 145,  98,  93,  60
	MOVE G6B,100, 150, 150, 100, 100, 100
	MOVE G6C,100, 150, 150, 100, 100, 100
	WAIT
	
	MOVE G6A, 90, 121,  36, 105, 115,  60
	MOVE G6D,116,  60, 146, 138,  93,  60
	MOVE G6B,100, 150, 150, 100, 100, 100
	MOVE G6C,100, 150, 150, 100, 100, 100
	WAIT

	MOVE G6A, 90,  98, 105,  64, 115,  60
	MOVE G6D,116,  50, 160, 160,  93,  60
	MOVE G6B,145, 110, 110, 100, 100, 100
	MOVE G6C,145, 110, 110, 100, 100, 100
	WAIT

	FOR i = 10 TO 15
		SPEED i
		MOVE G6B,145,  80,  80, 100, 100, 100
		MOVE G6C,145,  80,  80, 100, 100, 100
		WAIT
	
		MOVE G6B,145, 120, 120, 100, 100, 100
		MOVE G6C,145, 120, 120, 100, 100, 100
		WAIT
	NEXT i

	DELAY 1000
	SPEED 6

	MOVE G6A, 90,  98, 105,  64, 115,  60
	MOVE G6D,116,  50, 160, 160,  93,  60
	MOVE G6B,100, 160, 180, 100, 100, 100
	MOVE G6C,100, 160, 180, 100, 100, 100
	WAIT

	MOVE G6A, 90, 121,  36, 105, 115,  60
	MOVE G6D,116,  60, 146, 138,  93,  60
	MOVE G6B,100, 150, 150, 100, 100, 100
	MOVE G6C,100, 150, 150, 100, 100, 100
	WAIT
	SPEED 4

	MOVE G6A, 90,  98, 105, 115, 115,  60
	MOVE G6D,116,  74, 145,  98,  93,  60
	WAIT
	
	MOVE G6A, 85,  71, 152,  91, 112,  60
	MOVE G6D,112,  76, 145,  93,  92,  60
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
MOVE G6C, 90,  45,  70, 100, 100, 100
WAIT
right_shoot1:
	SPEED 6
MOVE G6A,115,  60, 180,  79,  95, 100
MOVE G6D, 90,  90, 127,  65, 116, 100
MOVE G6B, 80,  45,  70, 100, 100, 100
MOVE G6C,120,  45,  70, 100, 100, 100
WAIT
	SPEED 15
	HIGHSPEED SETON
right_shoot2:
MOVE G6A,115,  52, 180,  79,  95, 100
MOVE G6D, 90,  90, 127, 147, 116, 100
MOVE G6B,140,  45,  70, 100, 100, 100
MOVE G6C, 60,  45,  70, 100, 100, 100
WAIT
	DELAY 500
	HIGHSPEED SETOFF
right_shoot3:
	SPEED 5
MOVE G6A,115,  76, 145,  93, 102, 100
MOVE G6D, 70,  76, 145,  93, 104, 100
MOVE G6B,110,  45,  70, 100, 100, 100
MOVE G6C, 90,  45,  70, 100, 100, 100
WAIT
RETURN	
'================================================
left_shoot:
	SPEED 4
MOVE G6A, 70,  56, 180,  79, 102, 100
MOVE G6D,112,  56, 180,  79, 104, 100
MOVE G6B, 90,  45,  70, 100, 100, 100
MOVE G6C,110,  45,  70, 100, 100, 100
WAIT
left_shoot1:
	SPEED 6
MOVE G6A, 90,  90, 127,  65, 116, 100
MOVE G6D,115,  60, 180,  79,  95, 100
MOVE G6B,140,  45,  70, 100, 100, 100
MOVE G6C, 60,  45,  70, 100, 100, 100
WAIT
	SPEED 15
	HIGHSPEED SETON
left_shoot2:
MOVE G6A, 90,  90, 127, 147, 116, 100
MOVE G6D,115,  52, 180,  79,  95, 100
MOVE G6B, 60,  45,  70, 100, 100, 100
MOVE G6C,140,  45,  70, 100, 100, 100
WAIT
	DELAY 500
	HIGHSPEED SETOFF
left_shoot3:
	SPEED 5
MOVE G6A, 70,  76, 145,  93, 104, 100
MOVE G6D,115,  76, 145,  93, 102, 100
MOVE G6B, 90,  45,  70, 100, 100, 100
MOVE G6C,110,  45,  70, 100, 100, 100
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
	MOVE G6C, 130,  50,  85, 100, 100, 100
	WAIT
	MOVE G6A,  60, 165,  25, 160, 145, 100
	MOVE G6D,  60, 165,  25, 160, 145, 100
	MOVE G6B, 150,  60,  90, 100, 100, 100
	MOVE G6C, 150,  60,  90, 100, 100, 100
	WAIT
	MOVE G6A,  60, 165,  30, 165, 155, 100
	MOVE G6D,  60, 165,  30, 165, 155, 100
	MOVE G6B, 170,  10, 100, 100, 100, 100
	MOVE G6C, 170,  10, 100, 100, 100, 100
	WAIT
	SPEED 3
	MOVE G6A,  75, 165,  55, 165, 155, 100
	MOVE G6D,  75, 165,  55, 165, 155, 100
	MOVE G6B, 185,  10, 100, 100, 100, 100
	MOVE G6C, 185,  10, 100, 100, 100, 100
	WAIT
	SPEED 10
	MOVE G6A,  80, 155,  85, 150, 150, 100
	MOVE G6D,  80, 155,  85, 150, 150, 100
	MOVE G6B, 185,  40, 60,  100, 100, 100
	MOVE G6C, 185,  40, 60,  100, 100, 100
	WAIT
	MOVE G6A, 100, 130, 120,  80, 110, 100
	MOVE G6D, 100, 130, 120,  80, 110, 100
	MOVE G6B, 125, 160,  10, 100, 100, 100
	MOVE G6C, 125, 160,  10, 100, 100, 100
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
	MOVE G6C, 150, 160,  10, 100, 100, 100
	WAIT
	MOVE G6A,  80, 155,  85, 150, 150, 100
	MOVE G6D,  80, 155,  85, 150, 150, 100
	MOVE G6B, 185,  40, 60,  100, 100, 100
	MOVE G6C, 185,  40, 60,  100, 100, 100
	WAIT
	MOVE G6A,  75, 165,  55, 165, 155, 100
	MOVE G6D,  75, 165,  55, 165, 155, 100
	MOVE G6B, 185,  10, 100, 100, 100, 100
	MOVE G6C, 185,  10, 100, 100, 100, 100
	WAIT	
	MOVE G6A,  60, 165,  30, 165, 155, 100
	MOVE G6D,  60, 165,  30, 165, 155, 100
	MOVE G6B, 170,  10, 100, 100, 100, 100
	MOVE G6C, 170,  10, 100, 100, 100, 100
	WAIT	
	MOVE G6A,  60, 165,  25, 160, 145, 100
	MOVE G6D,  60, 165,  25, 160, 145, 100
	MOVE G6B, 150,  60,  90, 100, 100, 100
	MOVE G6C, 150,  60,  90, 100, 100, 100
	WAIT	
	MOVE G6A, 100, 155,  25, 140, 100, 100
	MOVE G6D, 100, 155,  25, 140, 100, 100
	MOVE G6B, 130,  50,  85, 100, 100, 100
	MOVE G6C, 130,  50,  85, 100, 100, 100
	WAIT	
	RETURN
'================================================	
'================================================
fast_walk: 
DIM A10 AS BYTE
	SPEED 10
	MOVE G6B,100,  30,  90, 100, 100, 100
	MOVE G6C,100,  30,  90, 100, 100, 100
	WAIT
	SPEED 7
fast_run01:
	MOVE G6A, 90,  72, 148,  93, 110,  70
	MOVE G6D,108,  75, 145,  93,  95,  70
	WAIT
	SPEED 15
fast_run02:
	MOVE G6A, 90,  95, 105, 115, 110,  70
	MOVE G6D,112,  75, 145,  93,  95,  70
	MOVE G6B, 90,  30,  90, 100, 100, 100
	MOVE G6C,110,  30,  90, 100, 100, 100
	WAIT
	SPEED 15
'----------------------------  4 times
	FOR A10 = 1 TO 4

fast_run20:
	MOVE G6A,100,  80, 119, 118, 106, 100
	MOVE G6D,105,  75, 145,  93, 100, 100
	MOVE G6B, 80,  30,  90, 100, 100, 100
	MOVE G6C,120,  30,  90, 100, 100, 100
fast_run21:
	MOVE G6A,105,  74, 140, 106, 100, 100
	MOVE G6D, 95, 105, 124,  93, 106, 100
	MOVE G6B,100,  30,  90, 100, 100, 100
	MOVE G6C,100,  30,  90, 100, 100, 100
fast_run22:
	MOVE G6D,100,  80, 119, 118, 106, 100
	MOVE G6A,105,  75, 145,  93, 100, 100
	MOVE G6C, 80,  30,  90, 100, 100, 100
	MOVE G6B,120,  30,  90, 100, 100, 100
fast_run23:
	MOVE G6D,105,  74, 140, 106, 100, 100
	MOVE G6A, 95, 105, 124,  93, 106, 100
	MOVE G6C,100,  30,  90, 100, 100, 100
	MOVE G6B,100,  30,  90, 100, 100, 100

	NEXT A10
'------------------------------
	SPEED 8
	MOVE G6A, 85,  80, 130,  95, 106, 100
	MOVE G6D,108,  73, 145,  93, 100, 100
	MOVE G6B, 80,  30,  90, 100, 100, 100
	MOVE G6C,120,  30,  90, 100, 100, 100
	WAIT
fast_run03:
	MOVE G6A, 90,  72, 148,  93, 110,  70
	MOVE G6D,108,  75, 145,  93,  93,  70
	WAIT
	SPEED 5

	RETURN
'================================================
'================================================
left_turn:
	SPEED 6
	MOVE G6D,  85,  71, 152,  91, 112,  60  
	MOVE G6A, 112,  76, 145,  93,  92,  60 
	MOVE G6C, 100,  40,  80,    ,    ,    ,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	WAIT

	SPEED 9
	MOVE G6A, 113,  75, 145,  97,  93,  60
	MOVE G6D,  90,  50, 157, 115, 112,  60 
	MOVE G6B, 105,  40,  70,    ,    ,    , 
	MOVE G6C,  90,  40,  70,    ,    ,    , 
	WAIT   

	MOVE G6A, 108,  78, 145,  98,  93,  60
	MOVE G6D,  95,  43, 169, 110, 110,  60 
	MOVE G6B, 105,  40,  70,    ,    ,    ,
	MOVE G6C,  80,  40,  70,    ,    ,    , 
	WAIT
	RETURN
'================================================
'================================================
right_turn:
	SPEED 6
	MOVE G6A,  85,  71, 152,  91, 112,  60  
	MOVE G6D, 112,  76, 145,  93,  92,  60 
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	MOVE G6C, 100,  40,  80,    ,    ,    ,
	WAIT

	SPEED 9
	MOVE G6D, 113,  75, 145,  97,  93,  60
	MOVE G6A,  90,  50, 157, 115, 112,  60 
	MOVE G6C, 105,  40,  70,    ,    ,    , 
	MOVE G6B,  90,  40,  70,    ,    ,    , 
	WAIT   

	MOVE G6D, 108,  78, 145,  98,  93,  60
	MOVE G6A,  95,  43, 169, 110, 110,  60 
	MOVE G6C, 105,  40,  70,    ,    ,    ,
	MOVE G6B,  80,  40,  70,    ,    ,    , 
	WAIT
	RETURN
'================================================
'================================================
forward_walk:

	SPEED 5
MOVE24  85,  71, 152,  91, 112,  60, 100,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 112,  76, 145,  93,  92,  60,
	
	SPEED 14 
'left up
MOVE24  90, 107, 105, 105, 114,  60,  90,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 114,  76, 145,  93,  90,  60,
'---------------------------------------
'left down
MOVE24  90,  56, 143, 122, 114,  60,  80,  40,  80,    ,    ,    , 105,  40,  80,    ,    ,    , 113,  80, 145,  90,  90,  60,
MOVE24  90,  46, 163, 112, 114,  60,  80,  40,  80,    ,    ,    , 105,  40,  80,    ,    ,    , 112,  80, 145,  90,  90,  60,
	
	SPEED 10
'left center
MOVE24 100,  66, 141, 113, 100, 100,  90,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 100,  83, 156,  80, 100, 100,
MOVE24 113,  78, 142, 105,  90,  60, 100,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    ,  90, 102, 136,  85, 114,  60,

	SPEED 14
'right up
MOVE24 113,  76, 145,  93,  90,  60, 100,  40,  80,    ,    ,    ,  90,  40,  80,    ,    ,    ,  90, 107, 105, 105, 114,  60,
			
'right down
MOVE24 113,  80, 145,  90,  90,  60, 105,  40,  80,    ,    ,    ,  80,  40,  80,    ,    ,    ,  90,  56, 143, 122, 114,  60,
MOVE24 112,  80, 145,  90,  90,  60, 105,  40,  80,    ,    ,    ,  80,  40,  80,    ,    ,    ,  90,  46, 163, 112, 114,  60,
		
	SPEED 10
'right center
MOVE24 100,  83, 156,  80, 100, 100, 100,  40,  80,    ,    ,    ,  90,  40,  80,    ,    ,    , 100,  66, 141, 113, 100, 100,
MOVE24  90, 102, 136,  85, 114,  60, 100,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 113,  78, 142, 105,  90,  60,
		
	SPEED 14
'left up
MOVE24  90, 107, 105, 105, 114,  60,  90,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 113,  76, 145,  93,  90,  60,
'---------------------------------------

	SPEED 5
MOVE24  85,  71, 152,  91, 112,  60, 100,  40,  80,    ,    ,    , 100,  40,  80,    ,    ,    , 112,  76, 145,  93,  92,  60,
	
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
	MOVE G6A,  85,  71, 152,  91, 112,  60,
	MOVE G6D, 112,  76, 145,  93,  92,  60,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	MOVE G6C, 100,  40,  80,    ,    ,    ,	
	WAIT
	RETURN
'---------------------------
left_shift2:
	MOVE G6D, 110,  92, 124,  97,  93,  70,
	MOVE G6A,  76,  72, 160,  82, 128,  70,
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
	MOVE G6A, 110,  92, 124,  97,  93,  70,
	MOVE G6D,  76,  72, 160,  82, 128,  70,
	MOVE G6B, 100,  35,  90,    ,    ,    ,
	MOVE G6C, 100,  35,  90,    ,    ,    ,
	WAIT
	RETURN
'---------------------------
left_shift5:
	MOVE G6D,  86,  83, 135,  97, 114,  60,
	MOVE G6A, 113,  78, 145,  93,  93,  60,
	MOVE G6C,  90,  40,  80,    ,    ,    , 
	MOVE G6B, 100,  40,  80,    ,    ,    , 
	WAIT
	RETURN
'---------------------------	
left_shift6:
	MOVE G6D,  85,  71, 152,  91, 112,  60,
	MOVE G6A, 112,  76, 145,  93,  92,  60,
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
	MOVE G6C,100,  30,  80, 100, 100, 100	
	WAIT

	RETURN
'================================================
standard_pose26:
	A26 = 1
	MOVE G6A,100,  76, 145,  93, 100, 100 
	MOVE G6D,100,  76, 145,  93, 100, 100  
	MOVE G6B,100,  30,  80, 100, 100, 100
	MOVE G6C,100,  30,  80, 100, 100, 100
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
	MOVE G6D,  85,  71, 152,  91, 112, 60  
	MOVE G6A, 112,  76, 145,  93,  92, 60 
	MOVE G6C, 100,  40,  80,  ,  ,  ,
	MOVE G6B, 100,  40,  80,  ,  ,  ,
	WAIT
	RETURN
	
right_shift2:
	MOVE G6A,110,  92, 124,  97,  93,  70
	MOVE G6D, 76,  72, 160,  82, 128,  70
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
	MOVE G6D,110,  92, 124,  97,  93,  70
	MOVE G6A, 76,  72, 160,  82, 128,  70
	MOVE G6B,100,  35,  90, , , ,
	MOVE G6C,100,  35,  90, , , ,
	WAIT
	RETURN

right_shift5:
	MOVE G6A, 86,  83, 135,  97, 114,  60
	MOVE G6D,113,  78, 145,  93,  93,  60
	MOVE G6B, 90,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,
	WAIT
	RETURN

right_shift6:
	MOVE G6A, 85,  71, 152,  91, 112,  60
	MOVE G6D,112,  76, 145,  93,  92,  60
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
	MOVE G6A, 85,  71, 152,  91, 112,  60
	MOVE G6D,112,  76, 145,  93,  92,  60
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
	RETURN

backward_walk2:
	MOVE G6A, 90, 107, 105, 105, 114,  60
	MOVE G6D,113,  78, 145,  93,  90,  60
	MOVE G6B, 90,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,
	WAIT
	RETURN
	
backward_walk9:
	MOVE G6A, 90,  56, 143, 122, 114,  60
	MOVE G6D,113,  80, 145,  90,  90,  60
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
	MOVE G6A,113,  76, 142, 105,  90,  60
	MOVE G6D, 90,  96, 136,  85, 114,  60	
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , , 
	WAIT
	RETURN

backward_walk6:
	MOVE G6D, 90, 107, 105, 105, 114,  60
	MOVE G6A,113,  78, 145,  93,  90,  60
	MOVE G6C,90,  40,  80, , , , 
	MOVE G6B,100,  40,  80, , , , 
	WAIT
	RETURN

backward_walk5:
	MOVE G6D, 90,  56, 143, 122, 114,  60
	MOVE G6A,113,  80, 145,  90,  90,  60
	MOVE G6C,80,  40,  80, , , , 
	MOVE G6B,105,  40,  80, , , , 
	WAIT
	RETURN

backward_walk4:
	MOVE G6D,100,  62, 146, 108, 100, 100 
	MOVE G6A,100,  88, 140,  86, 100, 100
	MOVE G6C,90,  40,  80, , ,,
	MOVE G6B,100,  40,  80, , , , 
	WAIT
	RETURN

backward_walk3:
	MOVE G6D,113,  76, 142, 105,  90,  60
	MOVE G6A, 90,  96, 136,  85, 114,  60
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
MOVE G6C,130,  50,  85, 100, 100, 100
WAIT

MOVE G6A, 60, 165,  30, 165, 155, 100
MOVE G6D, 60, 165,  30, 165, 155, 100
MOVE G6B,170,  10, 100, 100, 100, 100
MOVE G6C,170,  10, 100, 100, 100, 100
WAIT

MOVE G6A, 75, 165,  55, 165, 155, 100
MOVE G6D, 75, 165,  55, 165, 155, 100
MOVE G6B,185,  10, 100, 100, 100, 100
MOVE G6C,185,  10, 100, 100, 100, 100
WAIT

MOVE G6A, 80, 155,  85, 150, 150, 100
MOVE G6D, 80, 155,  85, 150, 150, 100
MOVE G6B,185,  40, 60,  100, 100, 100
MOVE G6C,185,  40, 60,  100, 100, 100
WAIT

MOVE G6A,100, 130, 120,  80, 110, 100
MOVE G6D,100, 130, 120,  80, 110, 100
MOVE G6B,130, 160,  10, 100, 100, 100
MOVE G6C,130, 160,  10, 100, 100, 100
WAIT

MOVE G6A,100, 160, 110, 140, 100, 100
MOVE G6D,100, 160, 110, 140, 100, 100
MOVE G6B,140,  70,  20, 100, 100, 100
MOVE G6C,140,  70,  20, 100, 100, 100
WAIT

SPEED 15
MOVE G6A,100,  56, 110,  26, 100, 100
MOVE G6D,100,  71, 177, 162, 100, 100
MOVE G6B,170,  40,  50, 100, 100, 100
MOVE G6C,170,  40,  50, 100, 100, 100
WAIT

MOVE G6A,100,  62, 110,  15, 100, 100
MOVE G6D,100,  71, 128, 113, 100, 100
MOVE G6B,190,  40,  50, 100, 100, 100
MOVE G6C,190,  40,  50, 100, 100, 100
WAIT

SPEED 15
MOVE G6A,100,  55, 110,  15, 100, 100
MOVE G6D,100,  55, 110,  15, 100, 100
MOVE G6B,190,  40,  50, 100, 100, 100
MOVE G6C,190,  40,  50, 100, 100, 100
WAIT

SPEED 10

MOVE G6A,100, 110, 100,  15, 100, 100
MOVE G6D,100, 110, 100,  15, 100, 100
MOVE G6B,170, 160, 115, 100, 100, 100
MOVE G6C,170, 160, 115, 100, 100, 100
WAIT

MOVE G6A,100, 170,  70,  15, 100, 100
MOVE G6D,100, 170,  70,  15, 100, 100
MOVE G6B,190, 170, 120, 100, 100, 100
MOVE G6C,190, 170, 120, 100, 100, 100
WAIT

MOVE G6A,100, 170,  30, 110, 100, 100
MOVE G6D,100, 170,  30, 110, 100, 100
MOVE G6B,190,  40,  60, 100, 100, 100
MOVE G6C,190,  40,  60, 100, 100, 100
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
	MOVE G6C,100,  30,  80, 100, 100, 100,	
	WAIT
	RETURN
'================================================
'================================================
left_tumbling:

SPEED 8
MOVE G6A,100, 135,  60, 123, 100, 100
MOVE G6D,100, 135,  60, 123, 100, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100, 100, 100
WAIT


DELAY 100
SPEED 3
MOVE G6A,114, 135,  60, 123, 105, 100
MOVE G6D, 88, 110,  91, 116, 100, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100, 100, 100
WAIT
DELAY 100
MOVE G6A,114, 135,  60, 123, 105, 100
MOVE G6D,89,  135,  60, 123, 100, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100, 100, 100
WAIT

MOVE G6A,120, 135,  60, 123, 110, 100
MOVE G6D, 89, 135,  60, 123, 130, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100, 100, 100
WAIT

SPEED 4
MOVE G6A,120, 135,  60, 123, 120, 100
MOVE G6D,89,  135,  60, 123, 158, 100
MOVE G6B,100, 165, 185, 100, 100, 100
MOVE G6C,100, 165, 185, 100, 100, 100
WAIT

SPEED 8
MOVE G6A,120, 131,  60, 123, 185, 100
MOVE G6D,120, 131,  60, 123, 183, 100
MOVE G6B,100, 165, 185, 100, 100, 100
MOVE G6C,100, 165, 185, 100, 100, 100
WAIT

DELAY 200

SPEED 5
MOVE G6A,120, 131,  60, 123, 185, 100
MOVE G6D,120, 131,  60, 123, 183, 100
MOVE G6B,100, 120, 145, 100, 100, 100
MOVE G6C,100, 120, 145, 100, 100, 100
WAIT

SPEED 6

MOVE G6A, 86, 112,  73, 127, 101, 100
MOVE G6D,105, 131,  60, 123, 183, 100
MOVE G6B,100, 120, 145, 100, 100, 100
MOVE G6C,100, 120, 145, 100, 100, 100
WAIT

SPEED 3
MOVE G6A, 86, 118,  73, 127, 101, 100
MOVE G6D,112, 131,  62, 123, 133, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100, 100, 100
WAIT

SPEED 3
MOVE G6A, 88, 115,  86, 115,  90, 100
MOVE G6D,107, 135,  62, 123, 113, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100, 100, 100
WAIT

SPEED 4
MOVE G6A,100, 135,  60, 123, 100, 100
MOVE G6D,100, 135,  60, 123, 100, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100, 100, 100
WAIT

RETURN
'================================================
'================================================
forward_punch:
	SPEED 15
	MOVE G6A, 92, 100, 110, 100, 107, 100
	MOVE G6D, 92, 100, 110, 100, 107, 100
	MOVE G6B,190, 150,  10, 100, 100, 100
	MOVE G6C,190, 150,  10, 100, 100, 100
	WAIT
	SPEED 15
	HIGHSPEED SETON

	MOVE G6B,190,  10,  75, 100, 100, 100
	MOVE G6C,190, 140,  10, 100, 100, 100
	WAIT
	DELAY 500
	MOVE G6B,190, 140,  10, 100, 100, 100
	MOVE G6C,190,  10,  75, 100, 100, 100
	WAIT
	DELAY 500
	
	MOVE G6A, 92, 100, 113, 100, 107, 100
	MOVE G6D, 92, 100, 113, 100, 107, 100
	MOVE G6B,190, 150,  10, 100, 100, 100
	MOVE G6C,190, 150,  10, 100, 100, 100
	WAIT
	
	HIGHSPEED SETOFF
	MOVE G6A,100, 115,  90, 110, 100, 100
	MOVE G6D,100, 115,  90, 110, 100, 100
	MOVE G6B,100,  80,  60, 100, 100, 100
	MOVE G6C,100,  80,  60, 100, 100, 100
	WAIT
	RETURN
'================================================
'================================================
righ_tumbling:

SPEED 8
MOVE G6A,100, 135,  60, 123, 100, 100
MOVE G6D,100, 135,  60, 123, 100, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100, 100, 100
WAIT
DELAY 100

SPEED 3
MOVE G6A, 83, 110,  91, 116, 100, 100
MOVE G6D,114, 135,  60, 123, 105, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100, 100, 100
WAIT
DELAY 100

MOVE G6A,89,  135,  60, 123, 100, 100
MOVE G6D,114, 135,  60, 123, 105, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100, 100, 100
WAIT

MOVE G6A, 89, 135,  60, 123, 130, 100
MOVE G6D,120, 135,  60, 123, 110, 100
MOVE G6B,100, 120, 140, 100, 100, 100
MOVE G6C,100, 120, 140, 100, 100, 100
WAIT

SPEED 4
MOVE G6A,89,  135,  60, 123, 158, 100
MOVE G6D,120, 135,  60, 123, 120, 100
MOVE G6B,100, 165, 185, 100, 100, 100
MOVE G6C,100, 165, 185, 100, 100, 100
WAIT

SPEED 8
MOVE G6A,120, 131,  60, 123, 183, 100
MOVE G6D,120, 131,  60, 123, 185, 100
MOVE G6B,100, 165, 185, 100, 100, 100
MOVE G6C,100, 165, 185, 100, 100, 100
WAIT

DELAY 200

SPEED 5
MOVE G6A,120, 131,  60, 123, 183, 100
MOVE G6D,120, 131,  60, 123, 185, 100
MOVE G6B,100, 120, 145, 100, 100, 100
MOVE G6C,100, 120, 145, 100, 100, 100
WAIT

SPEED 6
MOVE G6A,105, 131,  60, 123, 183, 100
MOVE G6D, 86, 112,  73, 127, 101, 100
MOVE G6B,100, 120, 145, 100, 100, 100
MOVE G6C,100, 120, 145, 100, 100, 100
WAIT

SPEED 3
MOVE G6A,112, 131,  62, 123, 133, 100
MOVE G6D, 86, 118,  73, 127, 101, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100, 100, 100
WAIT

SPEED 3
MOVE G6A,107, 135,  62, 123, 113, 100
MOVE G6D, 88, 115,  89, 115,  90, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100, 100, 100
WAIT

SPEED 4
MOVE G6A,100, 135,  60, 123, 100, 100
MOVE G6D,100, 135,  60, 123, 100, 100
MOVE G6B,100,  80,  80, 100, 100, 100
MOVE G6C,100,  80,  80, 100, 100, 100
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
MOVE G6C,  80,  50,  70, 100, 100, 100
WAIT

MOVE G6A, 100, 133,  71,  23, 100, 100
MOVE G6D, 100, 133,  71,  23, 100, 100
MOVE G6B,  10,  96,  15, 100, 100, 100
MOVE G6C,  10,  96,  14, 100, 100, 100
WAIT

MOVE G6A, 100, 133,  49,  23, 100, 100
MOVE G6D, 100, 133,  49,  23, 100, 100
MOVE G6B,  45, 116,  15, 100, 100, 100
MOVE G6C,  45, 116,  14, 100, 100, 100
WAIT

MOVE G6A, 100, 133,  49,  23, 100, 100
MOVE G6D, 100,  70, 180, 160, 100, 100
MOVE G6B,  45,  50,  70, 100, 100, 100
MOVE G6C,  45,  50,  70, 100, 100, 100
WAIT

SPEED 15
MOVE G6A, 100, 133, 180, 160, 100, 100
MOVE G6D, 100, 133, 180, 160, 100, 100
MOVE G6B,  10,  50,  70, 100, 100, 100
MOVE G6C,  10,  50,  70, 100, 100, 100
WAIT

HIGHSPEED SETON
MOVE G6A, 100,  95, 180, 160, 100, 100
MOVE G6D, 100,  95, 180, 160, 100, 100
MOVE G6B, 160,  50,  70, 100, 100, 100
MOVE G6C, 160,  50,  70, 100, 100, 100
WAIT

HIGHSPEED SETOFF

MOVE G6A, 100, 130, 120,  80, 110, 100
MOVE G6D, 100, 130, 120,  80, 110, 100
MOVE G6B, 130, 160,  10, 100, 100, 100
MOVE G6C, 130, 160,  10, 100, 100, 100
WAIT
	
GOSUB back_standing

RETURN
'================================================
back_standing:

	SPEED 10
	
	MOVE G6A,100, 130, 120,  80, 110, 100
	MOVE G6D,100, 130, 120,  80, 110, 100
	MOVE G6B,150, 160,  10, 100, 100, 100
	MOVE G6C,150, 160,  10, 100, 100, 100
	WAIT
	
	MOVE G6A, 80, 155,  85, 150, 150, 100
	MOVE G6D, 80, 155,  85, 150, 150, 100
	MOVE G6B,185,  40, 60,  100, 100, 100
	MOVE G6C,185,  40, 60,  100, 100, 100
	WAIT
		
	MOVE G6A, 75, 165,  55, 165, 155, 100
	MOVE G6D, 75, 165,  55, 165, 155, 100
	MOVE G6B,185,  10, 100, 100, 100, 100
	MOVE G6C,185,  10, 100, 100, 100, 100
	WAIT	
	
	MOVE G6A, 60, 165,  30, 165, 155, 100
	MOVE G6D, 60, 165,  30, 165, 155, 100
	MOVE G6B,170,  10, 100, 100, 100, 100
	MOVE G6C,170,  10, 100, 100, 100, 100
	WAIT	
	
	MOVE G6A, 60, 165,  25, 160, 145, 100
	MOVE G6D, 60, 165,  25, 160, 145, 100
	MOVE G6B,150,  60,  90, 100, 100, 100
	MOVE G6C,150,  60,  90, 100, 100, 100
	WAIT	
	
	MOVE G6A,100, 155,  25, 140, 100, 100
	MOVE G6D,100, 155,  25, 140, 100, 100
	MOVE G6B,130,  50,  85, 100, 100, 100
	MOVE G6C,130,  50,  85, 100, 100, 100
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
	MOVE G6D, 57, 115,  77, 125, 134, 100	
	MOVE G6B,107, 135, 108, 100, 100, 100
	MOVE G6C,112,  92,  99, 100, 100, 100
	WAIT
	DELAY 1000
	HIGHSPEED SETOFF
	SPEED 15
	GOSUB sit_pose
	RETURN
'================================================
left_attack1:
	MOVE G6A,  85,  71, 152,  91, 107, 60  
	MOVE G6D, 108,  76, 145,  93, 100, 60 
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
	MOVE G6C,107, 135, 108, 100, 100, 100
	WAIT	
	DELAY 1000
	HIGHSPEED SETOFF
	SPEED 15
	GOSUB sit_pose
	RETURN
'================================================
right_attack1:
	MOVE G6D,  85,  71, 152,  91, 107, 60  
	MOVE G6A, 108,  76, 145,  93, 100, 60 
	MOVE G6C, 100,  40,  80,  ,  ,  ,
	MOVE G6B, 100,  40,  80,  ,  ,  ,
	WAIT
	RETURN
'================================================
'================================================
left_forward:
	SPEED 7
	
	MOVE G6A,  85,  71, 152,  91, 107, 60  
	MOVE G6D, 108,  76, 145,  93, 100, 60 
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
	MOVE G6D,  85,  71, 152,  91, 107, 60  
	MOVE G6A, 108,  76, 145,  93, 100, 60 	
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
	MOVE G6C,150, 160,  10, 100, 100, 100
	WAIT
	
	MOVE G6A, 80, 155,  85, 150, 150, 100
	MOVE G6D, 80, 155,  85, 150, 150, 100
	MOVE G6B,185,  40, 60,  100, 100, 100
	MOVE G6C,185,  40, 60,  100, 100, 100
	WAIT
		
	MOVE G6A, 75, 165,  55, 165, 155, 100
	MOVE G6D, 75, 165,  55, 165, 155, 100
	MOVE G6B,185,  10, 100, 100, 100, 100
	MOVE G6C,185,  10, 100, 100, 100, 100
	WAIT	
	
	MOVE G6A, 60, 165,  30, 165, 155, 100
	MOVE G6D, 60, 165,  30, 165, 155, 100
	MOVE G6B,170,  10, 100, 100, 100, 100
	MOVE G6C,170,  10, 100, 100, 100, 100
	WAIT	
	
	MOVE G6A, 60, 165,  25, 160, 145, 100
	MOVE G6D, 60, 165,  25, 160, 145, 100
	MOVE G6B,150,  60,  90, 100, 100, 100
	MOVE G6C,150,  60,  90, 100, 100, 100
	WAIT	
	
	MOVE G6A,100, 155,  25, 140, 100, 100
	MOVE G6D,100, 155,  25, 140, 100, 100
	MOVE G6B,130,  50,  85, 100, 100, 100
	MOVE G6C,130,  50,  85, 100, 100, 100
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
	MOVE G6C,100, 130,  10, 100, 100, 100
	WAIT

	MOVE G6A,100,  10,  83, 140, 100, 100
	MOVE G6D,100,  10,  83, 140, 100, 100
	MOVE G6B, 20, 130,  10, 100, 100, 100
	MOVE G6C, 20, 130,  10, 100, 100, 100
	WAIT

	MOVE G6A,100, 126,  60,  50, 100, 100
	MOVE G6D,100, 126,  60,  50, 100, 100
	MOVE G6B, 20,  30,  90, 100, 100, 100
	MOVE G6C, 20,  30,  90, 100, 100, 100
	WAIT
	
	MOVE G6A,100, 165,  70,  15, 100, 100
	MOVE G6D,100, 165,  70,  15, 100, 100
	MOVE G6B, 30,  20,  95, 100, 100, 100
	MOVE G6C, 30,  20,  95, 100, 100, 100
	WAIT
	
	MOVE G6A,100, 165,  40, 100, 100, 100
	MOVE G6D,100, 165,  40, 100, 100, 100
	MOVE G6B,110,  70,  50, 100, 100, 100
	MOVE G6C,110,  70,  50, 100, 100, 100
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
MOVE G6C,177,  84,  11, 100, 100, 100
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
MOVE G6C,163,  17,  98, 100, 100, 100
MOVE G6D, 76, 165,  54, 162, 156, 100
	WAIT


' lean back for stand up
MOVE G6A, 60, 164,  21, 162, 136,    
MOVE G6B,145,  17,  98, 100, 100, 100
MOVE G6C,145,  17,  98, 100, 100, 100
MOVE G6D, 60, 164,  21, 162, 136,    
	WAIT


GOSUB standard_pose
RETURN

'*******************one hand pushup********************************

one_hand_pushup:

'spread left leg 
MOVE G6A,100,  60, 156, 100, 162, 100

MOVE G6C,160,  13,  88, 100, 100, 100
MOVE G6D,103,  59, 162,  71,  96, 100
	WAIT

'lift left arm
MOVE G6B,181, 169, 178, 100, 100, 100
	WAIT

FOR i = 0 TO 5
'bend arms

MOVE G6C,177,  84,  11, 100, 100, 100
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
MOVE G6C,100, 102,  98, 100, 100, 100
MOVE G6D, 97, 161,  27, 128, 104,    
	WAIT
RETURN

'***************************************
begin_pushup:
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
RETURN



'===========================================
jump:

'sit down (slightly)
MOVE G6C,102,  98, 100, 101, 100, 100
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
	MOVE G6C,165,  32,  82, 101, 100, 100
	MOVE G6B,165,  31,  80,  97, 100, 100
	WAIT
	
	SPEED 25
	
	FOR i=0 TO 10
		'Open
		MOVE G6B,165,  32,  82,  67, 100, 100
		MOVE G6C,165,  31,  80, 131, 100, 100
		
		'Close
		MOVE G6B,165,  32,  82,  96, 100, 100
		MOVE G6C,165,  31,  80, 102, 100, 100
	NEXT i
	SPEED 5
	WAIT

	GOTO standard_pose
NEXT count

RETURN

'================================================
dart_load:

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
	MOVE G6C, 100,  30,  80, 100, 100, 100	
WAIT
PTP SETOFF

ACCEL 15

FOR i = 0 TO 2
	'arms pos 1
	MOVE G6B, 100, 180,  10, 100, 100, 100
	DELAY 500
	MOVE G6C,100, 180,  10, 100, 100, 100
	WAIT
	MOVE G6B, 100,  10, 180, , , 
	DELAY 1
	MOVE G6C, 100,  10, 180, 100, 100, 100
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
	MOVE G6C,180,  10,  80, 100, 100, 100
	WAIT
	MOVE G6B,180,  10,  80, 100, 100, 100
	MOVE G6C,180,  10,  80, 100, 100, 100
	WAIT
NEXT i


GOSUB standard_pose
RETURN


'===================================
kungfu_routine:

GOSUB bow_pose

'swing arms
MOVE G6B,168, 137, 131,  96, 100, 100
MOVE G6C,174,  50,  74, 101, 100, 100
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
MOVE G6C,162,  19,  56, 112, 100, 100
MOVE G6B,160,  25,  44,  96, 100, 100

'Move right arm 
MOVE G6C,179,  31,  65, 112, 100, 100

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
	MOVE G6A,  85,  71, 152,  91, 112,  60,
	MOVE G6D, 112,  76, 145,  93,  92,  60,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	MOVE G6C, 100,  40,  80,    ,    ,    ,	
	WAIT
	SPEED 7
	MOVE G6D, 110,  92, 124,  97,  93,  70,
	MOVE G6A,  76,  72, 160,  82, 128,  70,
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
	MOVE G6A, 110,  92, 124,  97,  93,  70,
	MOVE G6D,  76,  72, 160,  82, 128,  70,
	MOVE G6B, 100,  35,  90,    ,    ,    ,
	MOVE G6C, 100,  35,  90,    ,    ,    ,
	WAIT
	SPEED 5
	MOVE G6D,  86,  83, 135,  97, 114,  60,
	MOVE G6A, 113,  78, 145,  93,  93,  60,
	MOVE G6C,  90,  40,  80,    ,    ,    , 
	MOVE G6B, 100,  40,  80,    ,    ,    , 
	WAIT
	MOVE G6D,  85,  71, 152,  91, 112,  60,
	MOVE G6A, 112,  76, 145,  93,  92,  60,
	MOVE G6C, 100,  40,  80,    ,    ,    ,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	WAIT
RETURN
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

spread_legsR:
	SPEED 5
	MOVE G6D,  85,  71, 152,  91, 112, 60  
	MOVE G6A, 112,  76, 145,  93,  92, 60 
	MOVE G6C, 100,  40,  80,  ,  ,  ,
	MOVE G6B, 100,  40,  80,  ,  ,  ,
	WAIT
	SPEED 7
	MOVE G6D,  86,  83, 135,  97, 114,  60,
	MOVE G6A, 113,  78, 145,  93,  93,  60,
	MOVE G6C,  90,  40,  80,    ,    ,    , 
	MOVE G6B, 100,  40,  80,    ,    ,    , 
	WAIT
	MOVE G6D,  85,  71, 152,  91, 112,  60,
	MOVE G6A, 112,  76, 145,  93,  92,  60,
	MOVE G6C, 100,  40,  80,    ,    ,    ,
	MOVE G6B, 100,  40,  80,    ,    ,    ,
	WAIT
RETURN		
'[][][][][][][][][][][][][][][][][][][][][][][][][][][][][][]

combine_legsR:
	SPEED 7
	MOVE G6D,110,  92, 124,  97,  93,  70
	MOVE G6A, 76,  72, 160,  82, 128,  70
	MOVE G6B,100,  35,  90, , , ,
	MOVE G6C,100,  35,  90, , , ,
	WAIT
	SPEED 5
	MOVE G6A, 86,  83, 135,  97, 114,  60
	MOVE G6D,113,  78, 145,  93,  93,  60
	MOVE G6B, 90,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,
	WAIT
	MOVE G6A, 85,  71, 152,  91, 112,  60
	MOVE G6D,112,  76, 145,  93,  92,  60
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
	MOVE G6A,  85,  71, 152,  91, 112,  60,
	MOVE G6D, 114,  76, 145,  93,  96,  60,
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
	MOVE G6A, 85,  71, 152,  91, 112,  60
	MOVE G6D,114,  76, 145,  93,  92,  60
	MOVE G6B,100,  40,  80, , , ,
	MOVE G6C,100,  40,  80, , , ,	
	WAIT
GOSUB standard_pose
	WAIT
	DELAY 400
'	(right)
	SPEED 5
	MOVE G6D,  85,  71, 152,  91, 112, 60  
	MOVE G6A, 114,  76, 145,  93,  92, 60 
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
	MOVE G6D, 85,  71, 152,  91, 112,  60
	MOVE G6A,114,  76, 145,  93,  92,  60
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
	MOVE G6C, 130,  50,  85, 100, 100, 100
	WAIT
	MOVE G6A,  60, 165,  25, 160, 145, 100
	MOVE G6D,  60, 165,  25, 160, 145, 100
	MOVE G6B, 150,  60,  90, 100, 100, 100
	MOVE G6C, 150,  60,  90, 100, 100, 100
	WAIT
	MOVE G6A,  60, 165,  30, 165, 155, 100
	MOVE G6D,  60, 165,  30, 165, 155, 100
	MOVE G6B, 170,  10, 100, 100, 100, 100
	MOVE G6C, 170,  10, 100, 100, 100, 100
	WAIT
	SPEED 3
	MOVE G6A,  75, 165,  55, 165, 155, 100
	MOVE G6D,  75, 165,  55, 165, 155, 100
	MOVE G6B, 185,  10, 100, 100, 100, 100
	MOVE G6C, 185,  10, 100, 100, 100, 100
	WAIT
	SPEED 10
	MOVE G6A,  80, 155,  85, 150, 150, 100
	MOVE G6D,  80, 155,  85, 150, 150, 100
	MOVE G6B, 185,  40, 60,  100, 100, 100
	MOVE G6C, 185,  40, 60,  100, 100, 100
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
	MOVE G6C, 185,  40, 60,  100, 100, 100
	WAIT
	MOVE G6A,  75, 165,  55, 165, 155, 100
	MOVE G6D,  75, 165,  55, 165, 155, 100
	MOVE G6B, 185,  10, 100, 100, 100, 100
	MOVE G6C, 185,  10, 100, 100, 100, 100
	WAIT	
	MOVE G6A,  60, 165,  30, 165, 155, 100
	MOVE G6D,  60, 165,  30, 165, 155, 100
	MOVE G6B, 170,  10, 100, 100, 100, 100
	MOVE G6C, 170,  10, 100, 100, 100, 100
	WAIT	
	MOVE G6A,  60, 165,  25, 160, 145, 100
	MOVE G6D,  60, 165,  25, 160, 145, 100
	MOVE G6B, 150,  60,  90, 100, 100, 100
	MOVE G6C, 150,  60,  90, 100, 100, 100
	WAIT	
	MOVE G6A, 100, 155,  25, 140, 100, 100
	MOVE G6D, 100, 155,  25, 140, 100, 100
	MOVE G6B, 130,  50,  85, 100, 100, 100
	MOVE G6C, 130,  50,  85, 100, 100, 100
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
MOVE G6C, 130, 160,  10, 100, 100, 100
WAIT
	SPEED 10
	
	MOVE G6A,100,  10, 100, 115, 100, 100
	MOVE G6D,100,  10, 100, 115, 100, 100
	MOVE G6B,100, 130,  10, 100, 100, 100
	MOVE G6C,100, 130,  10, 100, 100, 100
	WAIT

	MOVE G6A,100,  10,  83, 140, 100, 100
	MOVE G6D,100,  10,  83, 140, 100, 100
	MOVE G6B, 20, 130,  10, 100, 100, 100
	MOVE G6C, 20, 130,  10, 100, 100, 100
	WAIT

	MOVE G6A,100, 126,  60,  50, 100, 100
	MOVE G6D,100, 126,  60,  50, 100, 100
	MOVE G6B, 20,  30,  90, 100, 100, 100
	MOVE G6C, 20,  30,  90, 100, 100, 100
	WAIT
	
	MOVE G6A,100, 165,  70,  15, 100, 100
	MOVE G6D,100, 165,  70,  15, 100, 100
	MOVE G6B, 30,  20,  95, 100, 100, 100
	MOVE G6C, 30,  20,  95, 100, 100, 100
	WAIT
	
	MOVE G6A,100, 165,  40, 100, 100, 100
	MOVE G6D,100, 165,  40, 100, 100, 100
	MOVE G6B,110,  70,  50, 100, 100, 100
	MOVE G6C,110,  70,  50, 100, 100, 100
	WAIT
	
	GOSUB standard_pose
	RETURN





