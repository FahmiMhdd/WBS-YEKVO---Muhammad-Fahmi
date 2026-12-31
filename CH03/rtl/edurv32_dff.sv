// RTL3-001: Positive-edge-triggered 1-bit D flip-flop
module edurv32_dff (
    input  logic clk_i,
    input  logic d_i,
    output logic q_o
);
    always_ff @(posedge clk_i) begin
        q_o <= d_i;
    end
endmodule
