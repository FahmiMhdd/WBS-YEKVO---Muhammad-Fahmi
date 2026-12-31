module edurv32_bitfield_mask #(
    parameter int WIDTH = 32
) (
    input  logic [WIDTH-1:0] word_i,
    input  logic [WIDTH-1:0] mask_i,
    output logic [WIDTH-1:0] masked_o,
    output logic             nonzero_o
);
    assign masked_o  = word_i & mask_i;
    assign nonzero_o = |masked_o;
endmodule
