// RTL4-004: Shift (RV32 low 5-bit shamt) and signed/unsigned compare unit
module edurv32_shift_compare32 (
    input  logic [31:0] a_i,
    input  logic [31:0] b_i,
    output logic [31:0] sll_o,
    output logic [31:0] srl_o,
    output logic [31:0] sra_o,
    output logic        slt_o,
    output logic        sltu_o
);
    assign sll_o  = a_i << b_i[4:0];
    assign srl_o  = a_i >> b_i[4:0];
    assign sra_o  = $signed(a_i) >>> b_i[4:0];
    assign slt_o  = ($signed(a_i) < $signed(b_i));
    assign sltu_o = (a_i < b_i);
endmodule
