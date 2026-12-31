Add-Type -AssemblyName System.Drawing
$ErrorActionPreference = "Stop"

$figDir = "e:\MAGANGHUB\PR-01\evidence\figures"
New-Item -ItemType Directory -Force -Path $figDir | Out-Null

function New-Color([string]$hex) {
    return [System.Drawing.ColorTranslator]::FromHtml($hex)
}

function New-RoundRectPath([float]$x, [float]$y, [float]$w, [float]$h, [float]$r) {
    $path = New-Object System.Drawing.Drawing2D.GraphicsPath
    $d = $r * 2
    $path.AddArc($x, $y, $d, $d, 180, 90)
    $path.AddArc($x + $w - $d, $y, $d, $d, 270, 90)
    $path.AddArc($x + $w - $d, $y + $h - $d, $d, $d, 0, 90)
    $path.AddArc($x, $y + $h - $d, $d, $d, 90, 90)
    $path.CloseFigure()
    return $path
}

function Draw-Card($g, [float]$x, [float]$y, [float]$w, [float]$h, [string]$fillHex, [string]$borderHex, [string]$title, [string[]]$lines, [string]$titleColorHex = "#1B365D", [string]$badge = "") {
    $path = New-RoundRectPath $x $y $w $h 12
    $brush = New-Object System.Drawing.SolidBrush (New-Color $fillHex)
    $pen = New-Object System.Drawing.Pen (New-Color $borderHex), 2.5
    $g.FillPath($brush, $path)
    $g.DrawPath($pen, $path)

    $fTitle = New-Object System.Drawing.Font("Segoe UI", 12, [System.Drawing.FontStyle]::Bold)
    $fBody  = New-Object System.Drawing.Font("Consolas", 9.5, [System.Drawing.FontStyle]::Regular)
    $bTitle = New-Object System.Drawing.SolidBrush (New-Color $titleColorHex)
    $bBody  = New-Object System.Drawing.SolidBrush (New-Color "#1F2933")

    $g.DrawString($title, $fTitle, $bTitle, ($x + 12), ($y + 10))
    if ($badge -ne "") {
        $fBadge = New-Object System.Drawing.Font("Segoe UI", 8, [System.Drawing.FontStyle]::Bold)
        $bBadgeBg = New-Object System.Drawing.SolidBrush (New-Color "#1B365D")
        $bBadgeTx = New-Object System.Drawing.SolidBrush (New-Color "#FFFFFF")
        $bw = [Math]::Max(58, $badge.Length * 7.5 + 12)
        $bp = New-RoundRectPath ($x + $w - $bw - 10) ($y + 10) $bw 20 6
        $g.FillPath($bBadgeBg, $bp)
        $sf = New-Object System.Drawing.StringFormat
        $sf.Alignment = [System.Drawing.StringAlignment]::Center
        $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
        $g.DrawString($badge, $fBadge, $bBadgeTx, (New-Object System.Drawing.RectangleF(($x + $w - $bw - 10), ($y + 10), $bw, 20)), $sf)
        $bp.Dispose(); $bBadgeBg.Dispose(); $bBadgeTx.Dispose(); $fBadge.Dispose()
    }

    $ly = $y + 38
    foreach ($ln in $lines) {
        $g.DrawString($ln, $fBody, $bBody, ($x + 12), $ly)
        $ly += 17
    }
    $path.Dispose(); $brush.Dispose(); $pen.Dispose(); $fTitle.Dispose(); $fBody.Dispose(); $bTitle.Dispose(); $bBody.Dispose()
}

function Draw-Arrow($g, [float]$x1, [float]$y1, [float]$x2, [float]$y2, [string]$colorHex = "#2B5B84", [float]$width = 2.5, [string]$label = "", [float]$lxOff = 0, [float]$lyOff = -16) {
    $pen = New-Object System.Drawing.Pen (New-Color $colorHex), $width
    $cap = New-Object System.Drawing.Drawing2D.AdjustableArrowCap(5, 6)
    $pen.CustomEndCap = $cap
    $g.DrawLine($pen, $x1, $y1, $x2, $y2)
    if ($label -ne "") {
        $f = New-Object System.Drawing.Font("Consolas", 8.5, [System.Drawing.FontStyle]::Bold)
        $b = New-Object System.Drawing.SolidBrush (New-Color $colorHex)
        $mx = ($x1 + $x2) / 2 + $lxOff
        $my = ($y1 + $y2) / 2 + $lyOff
        $g.DrawString($label, $f, $b, $mx, $my)
        $f.Dispose(); $b.Dispose()
    }
    $pen.Dispose(); $cap.Dispose()
}

function New-Canvas([int]$w, [int]$h, [string]$title, [string]$subtitle) {
    $bmp = New-Object System.Drawing.Bitmap($w, $h)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit
    $g.Clear((New-Color "#FFFFFF"))

    $bHdr = New-Object System.Drawing.SolidBrush (New-Color "#1B365D")
    $g.FillRectangle($bHdr, 0, 0, $w, 68)
    $fT = New-Object System.Drawing.Font("Segoe UI", 16, [System.Drawing.FontStyle]::Bold)
    $fS = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Regular)
    $bW = New-Object System.Drawing.SolidBrush (New-Color "#FFFFFF")
    $bSub = New-Object System.Drawing.SolidBrush (New-Color "#CBD5E1")
    $g.DrawString($title, $fT, $bW, 28, 12)
    $g.DrawString($subtitle, $fS, $bSub, 28, 41)
    $bHdr.Dispose(); $fT.Dispose(); $fS.Dispose(); $bW.Dispose(); $bSub.Dispose()
    return @{ Bmp = $bmp; G = $g }
}

# =========================================================
# FIG 1: EduRV-32 Hari 01 Hierarchical Block Diagram
# =========================================================
$c = New-Canvas 1500 840 "Gambar 1 — Diagram Blok Hierarki EduRV-32 (Hari 01: Bab 0–6)" "PR-01 Muhammad Fahmi  |  Model & RTL Boundary: Frozen Ch04 ALU, Frozen Ch05 RegFile, Frozen Ch06 Decode  |  No Writeback Yet (Ch08/09)"
$g = $c.G

# Outer boundary
$outer = New-RoundRectPath 36 92 1428 712 16
$pOuter = New-Object System.Drawing.Pen (New-Color "#2B5B84"), 2
$pOuter.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
$bOuter = New-Object System.Drawing.SolidBrush (New-Color "#F8FAFC")
$g.FillPath($bOuter, $outer); $g.DrawPath($pOuter, $outer)
$outer.Dispose(); $pOuter.Dispose(); $bOuter.Dispose()

# Row 1: Foundations Ch00-Ch03
Draw-Card $g 64 120 310 155 "#EEF4FA" "#2B5B84" "CH00 — Baseline" @("and_gate.sv", "PASS -> FAIL -> PASS", "Evidence Ladder V0..V8", "No False Readiness") "#1B365D" "PR-D1.00"
Draw-Card $g 404 120 330 155 "#EEF4FA" "#2B5B84" "CH01 — Bits & Logic" @("NML=NMH=0.4V | -13=0xF3", "edurv32_logic_unit.sv", "edurv32_mask_unit_32.sv", "Bitfield Inspector (120 vec)") "#1B365D" "PR-D1.01"
Draw-Card $g 764 120 340 155 "#EEF4FA" "#2B5B84" "CH02 — Combinational" @("MUX2/Param | 5-to-32 Dec", "Priority Enc8 (256 pat)", "Compare32 (eq/ult/slt)", "Instruction Field Router") "#1B365D" "PR-D1.02"
Draw-Card $g 1134 120 300 155 "#EEF4FA" "#2B5B84" "CH03 — Sequential" @("DFF | RegParam | Counter", "Up/Down Cnt | FSM3 | Sync2", "Control Sequencer (Moore)", "IDLE -> LOAD -> EXEC -> DONE") "#1B365D" "PR-D1.03"

# Row 2: Active Datapath Slice (Ch06 -> Ch05 -> Ch04)
$sliceBox = New-RoundRectPath 64 316 1370 365 14
$bSlice = New-Object System.Drawing.SolidBrush (New-Color "#FFFFFF")
$pSlice = New-Object System.Drawing.Pen (New-Color "#0F6E6E"), 2.5
$g.FillPath($bSlice, $sliceBox); $g.DrawPath($pSlice, $sliceBox)
$fSL = New-Object System.Drawing.Font("Segoe UI", 11, [System.Drawing.FontStyle]::Bold)
$bSL = New-Object System.Drawing.SolidBrush (New-Color "#0F6E6E")
$g.DrawString("Integrated Slice: edurv32_decode_rf_alu_slice.sv (CH06 -> CH05 -> CH04)", $fSL, $bSL, 84, 326)
$sliceBox.Dispose(); $bSlice.Dispose(); $pSlice.Dispose(); $fSL.Dispose(); $bSL.Dispose()

Draw-Card $g 94 374 370 150 "#E6F4F1" "#0F6E6E" "CH06 — Instruction Fields" @("edurv32_instruction_fields.sv", "opcode[6:0], rd[11:7]", "funct3[14:12], rs1[19:15]", "rs2[24:20], funct7[31:25]") "#0F6E6E" "FROZEN"
Draw-Card $g 94 540 370 120 "#FFF7E6" "#D97706" "CH06 — Imm Gen (I/S/B/U/J)" @("edurv32_imm_gen.sv", "sign from inst[31]", "B/J bit[0]=0 | kind 5..7=ill") "#92400E" "FROZEN"
Draw-Card $g 524 374 370 140 "#E6F4F1" "#0F6E6E" "CH06 — ALU Decode" @("edurv32_alu_decode.sv", "OP (0x33) & OP-IMM (0x13)", "No SUBI | Non-ALU: v=0,ill=0", "9/9 Mutants Detected") "#0F6E6E" "FROZEN"
Draw-Card $g 524 530 370 130 "#EEF4FA" "#1B365D" "CH05 — Register File 32x32" @("edurv32_regfile.sv", "2 comb read | 1 sync write", "x0==0 hardwired | No reset", "Collision: OLD->NEW (6/6 mut)") "#1B365D" "FROZEN"
Draw-Card $g 964 410 435 215 "#EAF7EE" "#146C2E" "CH04 — 32-Bit ALU" @("edurv32_alu.sv (33-bit add/sub)", "0:ADD 1:SUB 2:AND 3:OR 4:XOR", "5:SLL 6:SRL 7:SRA 8:SLT 9:SLTU", "A..F -> result=0, illegal_o=1", "Flags: zero, neg, carry, ovf", "1316 Vectors | 8/8 Mutants") "#146C2E" "FROZEN"

# Arrows inside slice
Draw-Arrow $g 464 430 524 430 "#0F6E6E" 2.5 "opc/f3/f7" -22 -18
Draw-Arrow $g 464 495 524 565 "#1B365D" 2.5 "rs1/rs2" -22 -18
Draw-Arrow $g 894 445 964 465 "#0F6E6E" 2.8 "alu_op[3:0]" -32 -20
Draw-Arrow $g 894 585 964 555 "#1B365D" 2.8 "rdata1/2" -26 8

# Footer note inside outer
Draw-Card $g 64 702 1370 76 "#FEF2F2" "#DC2626" "Batas Cakupan Hari 01 (Deferred ke Hari 02–04)" @("rd_meta_o masih metadata (belum ada writeback otomatis)  |  imm_o & operand_b_is_imm_o belum terhubung ke MUX datapath (Bab 8)  |  PC/Branch/Memory/Control/Pipeline: Bab 7–18") "#991B1B" "OPEN"

$c.Bmp.Save("$figDir\fig1_edurv32_hierarchy.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $c.Bmp.Dispose()

# =========================================================
# FIG 2: CH03 FSM Control Sequencer
# =========================================================
$c = New-Canvas 1400 580 "Gambar 2 — Diagram FSM 2-Bit edurv32_control_sequencer (CH03)" "Tipe Output: Moore (load_enable_o, execute_enable_o, done_o)  |  Reset: Synchronous Active-High (reset_i)  |  Illegal Recovery -> IDLE"
$g = $c.G

Draw-Card $g 70 210 250 140 "#EEF4FA" "#1B365D" "IDLE (2'b00)" @("load_enable_o    = 0", "execute_enable_o = 0", "done_o           = 0", "Hold if start_i == 0") "#1B365D" "RESET"
Draw-Card $g 415 210 255 140 "#E6F4F1" "#0F6E6E" "LOAD (2'b01)" @("load_enable_o    = 1", "execute_enable_o = 0", "done_o           = 0", "Hold if load_complete=0") "#0F6E6E" "ACTIVE"
Draw-Card $g 765 210 265 140 "#FFF7E6" "#D97706" "EXECUTE (2'b10)" @("load_enable_o    = 0", "execute_enable_o = 1", "done_o           = 0", "Hold if exec_complete=0") "#92400E" "ACTIVE"
Draw-Card $g 1120 210 220 140 "#EAF7EE" "#146C2E" "DONE (2'b11)" @("load_enable_o    = 0", "execute_enable_o = 0", "done_o           = 1", "Auto -> IDLE next clk") "#146C2E" "COMMIT"

Draw-Arrow $g 320 280 415 280 "#1B365D" 3 "start_i = 1" -34 -22
Draw-Arrow $g 670 280 765 280 "#0F6E6E" 3 "load_done = 1" -38 -22
Draw-Arrow $g 1030 280 1120 280 "#D97706" 3 "exec_done = 1" -38 -22

# Return DONE -> IDLE
$pRet = New-Object System.Drawing.Pen (New-Color "#146C2E"), 3
$capRet = New-Object System.Drawing.Drawing2D.AdjustableArrowCap(5, 6)
$pRet.CustomEndCap = $capRet
$g.DrawLine($pRet, 1230, 350, 1230, 445)
$g.DrawLine($pRet, 1230, 445, 195, 445)
$g.DrawLine($pRet, 195, 445, 195, 350)
$fLbl = New-Object System.Drawing.Font("Consolas", 10, [System.Drawing.FontStyle]::Bold)
$bLbl = New-Object System.Drawing.SolidBrush (New-Color "#146C2E")
$g.DrawString("DONE -> IDLE otomatis (1 siklus clock)  |  Repeated/early start_i diabaikan saat LOAD/EXECUTE/DONE", $fLbl, $bLbl, 340, 455)

# Reset & Illegal recovery bar
$pRst = New-Object System.Drawing.Pen (New-Color "#DC2626"), 2.5
$pRst.DashStyle = [System.Drawing.Drawing2D.DashStyle]::Dash
$pRst.CustomEndCap = $capRet
$g.DrawLine($pRst, 195, 125, 195, 210)
$bRst = New-Object System.Drawing.SolidBrush (New-Color "#991B1B")
$g.DrawString("reset_i == 1 (dari state mana pun) ATAU illegal state -> IDLE", $fLbl, $bRst, 70, 98)

# Bottom summary bar
Draw-Card $g 70 495 1270 60 "#F8FAFC" "#CBD5E1" "Verifikasi Python (CH03)" @("9 skenario transisi PASS  |  Reset dari LOAD/EXECUTE/DONE PASS  |  Illegal encoding 99 -> IDLE PASS  |  3/3 mutan terdeteksi (missing_transition, reversed_output, wrong_edge_model)") "#1B365D" "PASS"

$pRet.Dispose(); $capRet.Dispose(); $pRst.Dispose(); $fLbl.Dispose(); $bLbl.Dispose(); $bRst.Dispose()
$c.Bmp.Save("$figDir\fig2_ch03_fsm_sequencer.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $c.Bmp.Dispose()

# =========================================================
# FIG 3: CH06 Machine Word 0x00C283B3 / 0x40C283B3 -> ALU
# =========================================================
$c = New-Canvas 1450 620 "Gambar 3 — Alur Machine Word ke ALU: 0x00C283B3 (ADD) & 0x40C283B3 (SUB)" "Bukti Inti Gate Hari 1  |  Anchor Word Ch06 -> Frozen Ch05 RegFile -> Frozen Ch04 ALU  |  rd=x7 Metadata Only (Belum Ada Writeback)"
$g = $c.G

# Bitfield header bar for 0x00C283B3
$fields = @(
    @{ Name="funct7 [31:25]"; Bits="0000000 (SUB: 0100000)"; W=290; Bg="#FEF3C7"; Bd="#D97706"; Tx="#92400E" },
    @{ Name="rs2 [24:20]";    Bits="01100 (x12)";            W=215; Bg="#DBEAFE"; Bd="#2563EB"; Tx="#1E40AF" },
    @{ Name="rs1 [19:15]";    Bits="00101 (x5)";             W=215; Bg="#DBEAFE"; Bd="#2563EB"; Tx="#1E40AF" },
    @{ Name="funct3 [14:12]"; Bits="000";                    W=155; Bg="#E0E7FF"; Bd="#4F46E5"; Tx="#3730A3" },
    @{ Name="rd [11:7]";      Bits="00111 (x7 meta)";        W=225; Bg="#F3E8FF"; Bd="#7E22CE"; Tx="#6B21A8" },
    @{ Name="opcode [6:0]";   Bits="0110011 (OP=0x33)";      W=260; Bg="#D1FAE5"; Bd="#059669"; Tx="#065F46" }
)
$fx = 45
foreach ($fd in $fields) {
    $rp = New-RoundRectPath $fx 108 $fd.W 84 8
    $bf = New-Object System.Drawing.SolidBrush (New-Color $fd.Bg)
    $pf = New-Object System.Drawing.Pen (New-Color $fd.Bd), 2
    $g.FillPath($bf, $rp); $g.DrawPath($pf, $rp)
    $f1 = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)
    $f2 = New-Object System.Drawing.Font("Consolas", 10, [System.Drawing.FontStyle]::Bold)
    $bt = New-Object System.Drawing.SolidBrush (New-Color $fd.Tx)
    $g.DrawString($fd.Name, $f1, $bt, ($fx + 10), 118)
    $g.DrawString($fd.Bits, $f2, $bt, ($fx + 10), 148)
    $fx += $fd.W + 2
    $rp.Dispose(); $bf.Dispose(); $pf.Dispose(); $f1.Dispose(); $f2.Dispose(); $bt.Dispose()
}

# Highlight bit 30 difference
$fBit = New-Object System.Drawing.Font("Segoe UI", 9.5, [System.Drawing.FontStyle]::Bold)
$bBit = New-Object System.Drawing.SolidBrush (New-Color "#B91C1C")
$g.DrawString("Perbedaan ADD vs SUB tepat 1 bit: Bit 30 (0x00C283B3 ^ 0x40C283B3 = 0x40000000)", $fBit, $bBit, 45, 200)
$fBit.Dispose(); $bBit.Dispose()

# Execution Flow Cards
Draw-Card $g 45 250 310 170 "#E6F4F1" "#0F6E6E" "1. ALU Decode (CH06)" @("opcode = 0x33 (OP)", "funct3 = 000", "funct7 = 0000000 -> ADD (0)", "funct7 = 0100000 -> SUB (1)", "valid_o=1, illegal_o=0") "#0F6E6E" "PASS"
Draw-Card $g 405 250 310 170 "#EEF4FA" "#1B365D" "2. RegFile Read (CH05)" @("raddr1_i = 5  (x5)", "raddr2_i = 12 (x12)", "Preloaded state:", "  rdata1_o = 7  (0x07)", "  rdata2_o = 11 (0x0B)") "#1B365D" "PASS"
Draw-Card $g 765 250 330 170 "#EAF7EE" "#146C2E" "3. Frozen ALU (CH04)" @("ADD (0x00C283B3):", "  7 + 11 = 18 (0x00000012)", "  z=0, n=0, c=0, v=0, ill=0", "SUB (0x40C283B3):", "  7 - 11 = -4 (0xFFFFFFFC)") "#146C2E" "PASS"
Draw-Card $g 1145 250 260 170 "#FEF2F2" "#DC2626" "4. Boundary (CH06)" @("rd_meta_o = 5'd7 (x7)", "BELUM ada writeback!", "x7 tetap tidak berubah", "hingga integrasi", "Bab 8–9 (Hari 02)") "#991B1B" "DEFERRED"

Draw-Arrow $g 355 335 405 335 "#0F6E6E" 3
Draw-Arrow $g 715 335 765 335 "#1B365D" 3
Draw-Arrow $g 1095 335 1145 335 "#DC2626" 3

Draw-Card $g 45 460 1360 120 "#F8FAFC" "#2B5B84" "Ringkasan Verifikasi Ch06 & Root-Cause MUT-06" @("• Anchor Word 0x00C283B3: rs1=5(7), rs2=12(11), alu_op=ADD -> result=18 (0x00000012)  [PASS]", "• Randomized R-Type Round-Trip (seed=20260601): 200 / 200 instruksi cocok eksak  [PASS]", "• MUT-06 (ignore_funct7_f3_000): 0x40C283B3 menghasilkan alu_op=0 (ADD) != 1 (SUB) -> CAUGHT  |  REPAIR_DIFF_BYTES = 0") "#1B365D" "GATE H1"

$c.Bmp.Save("$figDir\fig3_ch06_word_to_alu.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $c.Bmp.Dispose()

# =========================================================
# FIG 4: Digital Timing Trace (Python Cycle Model — NOT GTKWave)
# =========================================================
$c = New-Canvas 1450 700 "Gambar 4 — Digital Timing Trace dari Model Siklus Python (CH03 & CH05)" "CATATAN JUJUR: Dirender dari trace model Python terverifikasi (BUKAN tangkapan GTKWave VCD; simulasi SV masih OPEN/NOT RUN)"
$g = $c.G

$fSig = New-Object System.Drawing.Font("Consolas", 10, [System.Drawing.FontStyle]::Bold)
$fVal = New-Object System.Drawing.Font("Consolas", 8.5, [System.Drawing.FontStyle]::Bold)
$fHdr = New-Object System.Drawing.Font("Segoe UI", 11.5, [System.Drawing.FontStyle]::Bold)
$bTxt = New-Object System.Drawing.SolidBrush (New-Color "#1F2933")
$bNav = New-Object System.Drawing.SolidBrush (New-Color "#1B365D")
$bMut = New-Object System.Drawing.SolidBrush (New-Color "#52606D")

function Draw-BitWave($g, [float]$x0, [float]$y, [float]$cw, [int[]]$vals, [string]$label, [string]$colorHex) {
    $g.DrawString($label, $fSig, $bTxt, 45, ($y + 4))
    $p = New-Object System.Drawing.Pen (New-Color $colorHex), 2.5
    $hi = $y + 2; $lo = $y + 24
    for ($i = 0; $i -lt $vals.Length; $i++) {
        $cx = $x0 + $i * $cw
        $vy = $(if ($vals[$i] -eq 1) { $hi } else { $lo })
        if ($i -gt 0) {
            $prevY = $(if ($vals[$i-1] -eq 1) { $hi } else { $lo })
            if ($prevY -ne $vy) { $g.DrawLine($p, $cx, $prevY, $cx, $vy) }
        }
        $g.DrawLine($p, $cx, $vy, ($cx + $cw), $vy)
    }
    $p.Dispose()
}

function Draw-BusWave($g, [float]$x0, [float]$y, [float]$cw, [string[]]$vals, [string]$label, [string]$bgHex, [string]$bdHex) {
    $g.DrawString($label, $fSig, $bTxt, 45, ($y + 5))
    $bf = New-Object System.Drawing.SolidBrush (New-Color $bgHex)
    $pf = New-Object System.Drawing.Pen (New-Color $bdHex), 2
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    for ($i = 0; $i -lt $vals.Length; $i++) {
        $cx = $x0 + $i * $cw
        $rect = New-Object System.Drawing.RectangleF(($cx + 2), ($y + 1), ($cw - 4), 24)
        $g.FillRectangle($bf, $rect); $g.DrawRectangle($pf, $cx + 2, $y + 1, $cw - 4, 24)
        $g.DrawString($vals[$i], $fVal, $bNav, $rect, $sf)
    }
    $bf.Dispose(); $pf.Dispose()
}

# Panel 1: CH03 Control Sequencer (9 cycles)
$g.DrawString("A. Trace CH03 edurv32_control_sequencer (9 Skenario dari ch03_control_sequencer_trace.csv)", $fHdr, $bNav, 45, 86)
$x0 = 260; $cw = 122
$pGrid = New-Object System.Drawing.Pen (New-Color "#E2E8F0"), 1
for ($i = 0; $i -le 9; $i++) {
    $gx = $x0 + $i * $cw
    $g.DrawLine($pGrid, $gx, 115, $gx, 375)
    if ($i -lt 9) { $g.DrawString("Cyc $i", $fVal, $bMut, ($gx + 40), 112) }
}
Draw-BitWave $g $x0 135 $cw @(1,0,0,0,0,0,0,0,1) "reset_i"        "#DC2626"
Draw-BitWave $g $x0 170 $cw @(0,1,0,1,1,0,1,1,0) "start_i"        "#2563EB"
Draw-BitWave $g $x0 205 $cw @(0,0,0,1,0,0,0,0,0) "load_complete"  "#0F6E6E"
Draw-BitWave $g $x0 240 $cw @(0,0,0,0,0,1,0,0,0) "exec_complete"  "#D97706"
Draw-BusWave $g $x0 275 $cw @("IDLE","LOAD","LOAD","EXEC","EXEC","DONE","IDLE","LOAD","IDLE") "state_o (next)" "#EEF4FA" "#1B365D"
Draw-BitWave $g $x0 310 $cw @(0,1,1,0,0,0,0,1,0) "load_enable_o"  "#0F6E6E"
Draw-BitWave $g $x0 345 $cw @(0,0,0,1,1,0,0,0,0) "exec_enable_o"  "#D97706"
Draw-BitWave $g $x0 380 $cw @(0,0,0,0,0,1,0,0,0) "done_o"         "#146C2E"

# Panel 2: CH05 RegFile Collision (ADR-RF-002)
$g.DrawString("B. Trace CH05 Register File Collision Same-Address x7 (ADR-RF-002: OLD sebelum edge -> NEW sesudah edge)", $fHdr, $bNav, 45, 442)
$cw2 = 275
for ($i = 0; $i -le 4; $i++) {
    $gx = $x0 + $i * $cw2
    $g.DrawLine($pGrid, $gx, 472, $gx, 635)
}
$g.DrawString("Pre-Edge (OLD)", $fVal, $bMut, ($x0 + 82), 470)
$g.DrawString("Rising Edge (Commit)", $fVal, $bMut, ($x0 + $cw2 + 62), 470)
$g.DrawString("Post-Edge (NEW)", $fVal, $bMut, ($x0 + 2*$cw2 + 80), 470)
$g.DrawString("Next Cycle (Hold)", $fVal, $bMut, ($x0 + 3*$cw2 + 78), 470)
Draw-BitWave $g $x0 495 $cw2 @(0,1,0,0)          "clk_i (posedge)" "#1B365D"
Draw-BitWave $g $x0 530 $cw2 @(1,1,0,0)          "we_i (waddr=x7)" "#0F6E6E"
Draw-BusWave $g $x0 565 $cw2 @("0xA5A55A5A","0xA5A55A5A","0x00000000","0x00000000") "wdata_i" "#FFF7E6" "#D97706"
Draw-BusWave $g $x0 600 $cw2 @("0x11111111 (OLD)","0xA5A55A5A (NEW)","0xA5A55A5A","0xA5A55A5A") "rdata1_o / rdata2_o" "#EAF7EE" "#146C2E"

# Footer note
$g.DrawString("Sumber data: CH03/model/ch03_models.py & CH05/model/regfile_model.py (Python 3.13.0). Simulasi Icarus Verilog / GTKWave tetap OPEN/NOT RUN.", $fVal, $bMut, 45, 658)

$pGrid.Dispose(); $fSig.Dispose(); $fVal.Dispose(); $fHdr.Dispose(); $bTxt.Dispose(); $bNav.Dispose(); $bMut.Dispose()
$c.Bmp.Save("$figDir\fig4_digital_timing_traces.png", [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $c.Bmp.Dispose()

Write-Output "Generated 4 PNG diagrams in $figDir"
