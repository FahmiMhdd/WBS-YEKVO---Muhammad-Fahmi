// RTL5-004: FROZEN EduRV-32 32x32 Register File (Book Ch05 Section 5.5.1)
module edurv32_regfile (
    input  logic        clk_i,
    input  logic [4:0]  raddr1_i,
    input  logic [4:0]  raddr2_i,
    output logic [31:0] rdata1_o,
    output logic [31:0] rdata2_o,
    input  logic        we_i,
    input  logic [4:0]  waddr_i,
    input  logic [31:0] wdata_i
);
    logic [31:0] regs_q [0:31];

    always_ff @(posedge clk_i) begin
        if (we_i && (waddr_i != 5'd0)) begin
            regs_q[waddr_i] <= wdata_i;
        end
    end

    always_comb begin
        if (raddr1_i == 5'd0)
            rdata1_o = 32'h0000_0000;
        else
            rdata1_o = regs_q[raddr1_i];
    end

    always_comb begin
        if (raddr2_i == 5'd0)
            rdata2_o = 32'h0000_0000;
        else
            rdata2_o = regs_q[raddr2_i];
    end
endmodule
