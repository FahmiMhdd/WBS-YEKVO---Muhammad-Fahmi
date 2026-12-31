// RTL01-003: Corrected width and signedness reference snippets
module rtl01_003_width_signedness_examples (
    input  logic [15:0] a16_i,
    input  logic [7:0]  a8_i,
    input  logic [7:0]  b8_i,
    input  logic [31:0] sa_i,
    input  logic [31:0] sb_i,
    output logic [7:0]  trunc_explicit_o,
    output logic [31:0] sign_ext_o,
    output logic        signed_lt_o,
    output logic [7:0]  sized_inc_o,
    output logic [8:0]  sum_with_carry_o
);
    assign trunc_explicit_o = a16_i[7:0];
    assign sign_ext_o       = {{24{b8_i[7]}}, b8_i};
    assign signed_lt_o      = ($signed(sa_i) < $signed(sb_i));
    assign sized_inc_o      = a8_i + 8'd1;
    assign sum_with_carry_o = {1'b0, a8_i} + {1'b0, b8_i};
endmodule
