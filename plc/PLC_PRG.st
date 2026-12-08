PROGRAM PLC_PRG
VAR
	bS1_Obs : BOOL;
    bS2_Obs : BOOL;
    bS3_Obs : BOOL;
    iFault : INT := 2;        // 0 = none, 1 = stuck-ON, 2 = stuck-OFF
    iFaultSensor : INT := 3;    // 1, 2 or 3
    diInjectCycle : DINT := 475; // global cycle when the fault starts
    myConveyor : FB_Plant;
    bStartSystem : BOOL := TRUE;
    rtS1 : R_TRIG;
	rtS2 : R_TRIG;
    rtS3 : R_TRIG;
    ftS1 : F_TRIG;
    ftS2 : F_TRIG;
    ftS3 : F_TRIG;
    iRise1 : DINT;
    iRise2 : DINT;
    iRise3 : DINT;
    iFall1 : DINT;
    iFall2 : DINT;
    iFall3 : DINT;
    bP1Pass : BOOL;
	diGlobalCycle : DINT := 0;
END_VAR
 	diGlobalCycle := diGlobalCycle + 1;
	
	myConveyor(
		bRun := bStartSystem,
		rSpeed_mm_s := 200.0,
		rCycleTime_s := 0.01
	);
	
	bS1_Obs := myConveyor.bS1_True;
	bS2_Obs := myConveyor.bS2_True;
	bS3_Obs := myConveyor.bS3_True;
	
	IF (iFault > 0) AND (diGlobalCycle >= diInjectCycle) THEN
		IF iFaultSensor = 1 THEN
			IF iFault = 1 THEN bS1_Obs := TRUE;
			ELSIF iFault = 2 THEN bS1_Obs := FALSE;
			END_IF;
		ELSIF iFaultSensor = 2 THEN
			IF iFault = 1 THEN bS2_Obs := TRUE;
			ELSIF iFault = 2 THEN bS2_Obs := FALSE;
			END_IF;
		ELSIF iFaultSensor = 3 THEN
			IF iFault = 1 THEN bS3_Obs := TRUE;
			ELSIF iFault = 2 THEN bS3_Obs := FALSE;
			END_IF;
		END_IF;
	END_IF;
	
	rtS1(CLK := bS1_Obs);
	rtS2(CLK := bS2_Obs);
	rtS3(CLK := bS3_Obs);
	ftS1(CLK := bS1_Obs);
	ftS2(CLK := bS2_Obs);
	ftS3(CLK := bS3_Obs);
	
	IF rtS1.Q THEN iRise1 := myConveyor.diCycle; END_IF;
	IF rtS2.Q THEN iRise2 := myConveyor.diCycle; END_IF;
	IF rtS3.Q THEN iRise3 := myConveyor.diCycle; END_IF;
	
	IF ftS1.Q THEN iFall1 := myConveyor.diCycle; END_IF;
	IF ftS2.Q THEN iFall2 := myConveyor.diCycle; END_IF;
	IF ftS3.Q THEN iFall3 := myConveyor.diCycle; END_IF;
	
	bP1Pass := (iRise1 = 50) AND (iRise2 = 250) AND (iRise3 = 450)
		   AND (iFall1 = 100) AND (iFall2 = 300) AND (iFall3 = 500);

END_PROGRAM
