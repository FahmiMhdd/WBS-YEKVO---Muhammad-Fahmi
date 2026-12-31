// RTL3-006: Two-flop synchronizer for slow persistent single-bit level only
module edurv32_sync2 (
    input  logic clk_i,
    input  logic reset_i,
    input  logic async_i,
    output logic sync_o
);
    logic meta_q;

    always_ff @(posedge clk_i) begin
        if (reset_i) begin
            meta_q <= 1'b0;
            sync_o <= 1'b0;
        end else begin
            meta_q <= async_i;
            sync_o <= meta_q;
        end
    end
endmodule
