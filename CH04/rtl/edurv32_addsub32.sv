// RTL4-003: Shared 32-bit add/subtract unit
module edurv32_addsub32 (
    input  logic [31:0] a_i,
    input  logic [31:0] b_i,
    input  logic        sub_i,
    output logic [31:0] result_o,
    output logic        carry_o,
    output logic        overflow_o
);
    logic [31:0] b_eff;
    logic [32:0] sum33;

    assign b_eff    = b_i ^ {32{sub_i}};
    assign sum33    = {1'b0, a_i} + {1'b0, b_eff} + {32'b0, sub_i};
    assign result_o = sum33[31:0];
    assign carry_o  = sum33[32];
    assign overflow_o = sub_i
        ? ((a_i[31] ^ b_i[31]) & (a_i[31] ^ sum33[31]))
        : (~(a_i[31] ^ b_i[31]) & (a_i[31] ^ sum33[31]));
endmodule
