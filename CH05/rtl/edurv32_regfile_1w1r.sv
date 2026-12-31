// RTL5-001: 1W1R state bank (x0 immutable, no reset on x1..x31)
module edurv32_regfile_1w1r (
    input  logic        clk_i,
    input  logic [4:0]  raddr_i,
    output logic [31:0] rdata_o,
    input  logic        we_i,
    input  logic [4:0]  waddr_i,
    input  logic [31:0] wdata_i
);
    logic [31:0] regs_q [0:31];

    always_ff @(posedge clk_i) begin
        if (we_i && (waddr_i != 5'd0))
            regs_q[waddr_i] <= wdata_i;
    end

    assign rdata_o = (raddr_i == 5'd0) ? 32'h0000_0000 : regs_q[raddr_i];
endmodule
