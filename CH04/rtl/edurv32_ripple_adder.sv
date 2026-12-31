// RTL4-002: Parameterized ripple-carry adder (educational carry-chain model)
module edurv32_ripple_adder #(
    parameter int WIDTH = 4
) (
    input  logic [WIDTH-1:0] a_i,
    input  logic [WIDTH-1:0] b_i,
    input  logic             carry_i,
    output logic [WIDTH-1:0] sum_o,
    output logic             carry_o
);
    logic [WIDTH:0] c;
    assign c[0] = carry_i;

    genvar i;
    generate
        for (i = 0; i < WIDTH; i++) begin : gen_fa
            edurv32_full_adder u_fa (
                .a_i     (a_i[i]),
                .b_i     (b_i[i]),
                .carry_i (c[i]),
                .sum_o   (sum_o[i]),
                .carry_o (c[i+1])
            );
        end
    endgenerate

    assign carry_o = c[WIDTH];
endmodule
