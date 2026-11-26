// Nand2Tetris Capstone - Make the Computer Draw a Box
// K = 18
// Starting row = 18
// Height = 20 rows
// Width = 48 pixels

(MAIN_LOOP)
    @KBD
    D=M
    @SET_DRAW
    D;JNE

    @SET_CLEAR
    0;JMP

(SET_DRAW)
    @R15
    M=-1
    @BOX_SETUP
    0;JMP

(SET_CLEAR)
    @R15
    M=0

(BOX_SETUP)
    @16960
    D=A
    @R13
    M=D

    @20
    D=A
    @R14
    M=D

(ROW_LOOP)
    // First 16 pixels
    @R15
    D=M
    @R13
    A=M
    M=D

    @R13
    M=M+1

    // Second 16 pixels
    @R15
    D=M
    @R13
    A=M
    M=D

    @R13
    M=M+1

    // Third 16 pixels
    @R15
    D=M
    @R13
    A=M
    M=D

    // Move to the next screen row
    @30
    D=A
    @R13
    M=D+M

    // Decrease remaining row count
    @R14
    MD=M-1
    @ROW_LOOP
    D;JGT

    @MAIN_LOOP
    0;JMP