// FB_Plant (second block of test_code.txt)
FUNCTION_BLOCK FB_Plant
VAR_INPUT
    bRun : BOOL;
    rSpeed_mm_s : LREAL := 200.0;
    rCycleTime_s : LREAL := 0.01;
END_VAR
VAR_OUTPUT
    bS1_True : BOOL;
    bS2_True : BOOL;
    bS3_True : BOOL;
    rPosition_mm : LREAL;
    diCycle : DINT;
END_VAR
VAR
    rProductLength_mm : LREAL := 100.0;
    rConveyorLength_mm : LREAL := 1000.0;
    rS1_Pos : LREAL := 100.0;
    rS2_Pos : LREAL := 500.0;
    rS3_Pos : LREAL := 900.0;
    rEps : LREAL := 0.000001;
    bProductActive : BOOL := FALSE;
END_VAR

IF bRun AND NOT bProductActive THEN
    bProductActive := TRUE;
    diCycle := 0;
    rPosition_mm := 0.0;
END_IF;

IF bRun AND bProductActive THEN
    diCycle := diCycle + 1;
    rPosition_mm := DINT_TO_LREAL(diCycle) * rSpeed_mm_s * rCycleTime_s;
    IF rPosition_mm > rConveyorLength_mm + rEps THEN
        bProductActive := FALSE;
        diCycle := 0;
        rPosition_mm := 0.0;
    END_IF;
END_IF;

bS1_True := bProductActive AND (rPosition_mm >= rS1_Pos - rEps) AND (rPosition_mm < rS1_Pos + rProductLength_mm - rEps);
bS2_True := bProductActive AND (rPosition_mm >= rS2_Pos - rEps) AND (rPosition_mm < rS2_Pos + rProductLength_mm - rEps);
bS3_True := bProductActive AND (rPosition_mm >= rS3_Pos - rEps) AND (rPosition_mm < rS3_Pos + rProductLength_mm - rEps);
END_FUNCTION_BLOCK
