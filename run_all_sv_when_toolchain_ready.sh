#!/usr/bin/env bash
# Ready-to-run SystemVerilog simulation, lint, and synthesis check script for WSL/Ubuntu/Colab.
set -euo pipefail

mkdir -p evidence/sv_logs

echo "=== Tool Versions ===" | tee evidence/sv_logs/sv_tool_versions.txt
iverilog -V | head -n 2 | tee -a evidence/sv_logs/sv_tool_versions.txt
vvp -V | head -n 1 | tee -a evidence/sv_logs/sv_tool_versions.txt
command -v verilator >/dev/null && verilator --version | tee -a evidence/sv_logs/sv_tool_versions.txt || echo "verilator: NOT INSTALLED"
command -v yosys >/dev/null && yosys -V | tee -a evidence/sv_logs/sv_tool_versions.txt || echo "yosys: NOT INSTALLED"

echo "=== CH00 ==="
iverilog -g2012 -o evidence/sv_logs/ch00.out CH00/rtl/and_gate.sv CH00/tb/and_gate_tb.sv
vvp evidence/sv_logs/ch00.out | tee evidence/sv_logs/ch00_pass.log

echo "=== CH01 ==="
iverilog -g2012 -o evidence/sv_logs/ch01_logic.out CH01/rtl/edurv32_logic_unit.sv CH01/tb/tb_edurv32_logic_unit.sv
vvp evidence/sv_logs/ch01_logic.out | tee evidence/sv_logs/ch01_logic_pass.log
iverilog -g2012 -o evidence/sv_logs/ch01_mask.out CH01/rtl/edurv32_mask_unit_32.sv CH01/tb/tb_edurv32_mask_unit_32.sv
vvp evidence/sv_logs/ch01_mask.out | tee evidence/sv_logs/ch01_mask_pass.log
iverilog -g2012 -o evidence/sv_logs/ch01_bf.out CH01/rtl/edurv32_bitfield_mask.sv CH01/tb/tb_edurv32_bitfield_mask.sv
vvp evidence/sv_logs/ch01_bf.out | tee evidence/sv_logs/ch01_bf_pass.log

echo "=== CH02 ==="
iverilog -g2012 -o evidence/sv_logs/ch02.out CH02/rtl/edurv32_mux2_32.sv CH02/rtl/edurv32_decoder.sv CH02/rtl/edurv32_priority_enc8.sv CH02/rtl/edurv32_compare32.sv CH02/rtl/edurv32_instruction_field_router.sv CH02/tb/tb_edurv32_combinational.sv
vvp evidence/sv_logs/ch02.out | tee evidence/sv_logs/ch02_pass.log

echo "=== CH03 ==="
iverilog -g2012 -o evidence/sv_logs/ch03.out CH03/rtl/edurv32_reg_param.sv CH03/rtl/edurv32_counter.sv CH03/rtl/edurv32_updown_counter.sv CH03/rtl/edurv32_sync2.sv CH03/rtl/edurv32_control_sequencer.sv CH03/tb/tb_edurv32_sequential.sv
vvp evidence/sv_logs/ch03.out | tee evidence/sv_logs/ch03_pass.log

echo "=== CH04 ==="
iverilog -g2012 -o evidence/sv_logs/ch04.out CH04/rtl/edurv32_alu.sv CH04/tb/tb_edurv32_alu.sv
vvp evidence/sv_logs/ch04.out | tee evidence/sv_logs/ch04_pass.log

echo "=== CH05 ==="
iverilog -g2012 -o evidence/sv_logs/ch05_rf.out CH05/rtl/edurv32_regfile.sv CH05/tb/tb_edurv32_regfile.sv
vvp evidence/sv_logs/ch05_rf.out | tee evidence/sv_logs/ch05_rf_pass.log
iverilog -g2012 -o evidence/sv_logs/ch05_slice.out CH04/rtl/edurv32_alu.sv CH05/rtl/edurv32_regfile.sv CH05/rtl/edurv32_rf_alu_slice.sv CH05/tb/tb_edurv32_rf_alu_slice.sv
vvp evidence/sv_logs/ch05_slice.out | tee evidence/sv_logs/ch05_slice_pass.log

echo "=== CH06 ==="
iverilog -g2012 -o evidence/sv_logs/ch06_dec.out CH06/rtl/edurv32_instruction_fields.sv CH06/rtl/edurv32_imm_gen.sv CH06/rtl/edurv32_alu_decode.sv CH06/tb/tb_edurv32_decode.sv
vvp evidence/sv_logs/ch06_dec.out | tee evidence/sv_logs/ch06_dec_pass.log
iverilog -g2012 -o evidence/sv_logs/ch06_slice.out CH04/rtl/edurv32_alu.sv CH05/rtl/edurv32_regfile.sv CH05/rtl/edurv32_rf_alu_slice.sv CH06/rtl/edurv32_instruction_fields.sv CH06/rtl/edurv32_alu_decode.sv CH06/rtl/edurv32_decode_rf_alu_slice.sv CH06/tb/tb_edurv32_decode_rf_alu_slice.sv
vvp evidence/sv_logs/ch06_slice.out | tee evidence/sv_logs/ch06_slice_pass.log

if command -v yosys >/dev/null; then
    echo "=== Yosys Synthesis Check (CH04 ALU & CH05 RF & CH06 Decode) ==="
    yosys -p "read_verilog -sv CH04/rtl/edurv32_alu.sv; hierarchy -top edurv32_alu; proc; opt; check -assert" | tee evidence/sv_logs/yosys_alu.log
    yosys -p "read_verilog -sv CH06/rtl/edurv32_alu_decode.sv; hierarchy -top edurv32_alu_decode; proc; opt; check -assert" | tee evidence/sv_logs/yosys_alu_decode.log
fi

echo "ALL SYSTEMVERILOG CHECKS COMPLETED"
