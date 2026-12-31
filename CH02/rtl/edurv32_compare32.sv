// RTL02-004: 32-bit equality, unsigned, and signed comparator
module edurv32_compare32 (
    input  logic [31:0] a_i,
    input  logic [31:0] b_i,
    output logic        eq_o,
    output logic        ult_o,
    output logic        ugt_o,
    output logic        slt_o,
    output logic        sgt_o
);
    assign eq_o  = (a_i == b_i);
    assign ult_o = (a_i < b_i);
    assign ugt_o = (a_i > b_i);
    assign slt_o = ($signed(a_i) < $signed(b_i));
    assign sgt_o = ($signed(a_i) > $signed(b_i));
endmodule
