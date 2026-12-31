// RTL5-002: Dual combinational read wrapper (independent read addresses)
module edurv32_regfile_2r (
    input  logic        clk_i,
    input  logic [4:0]  raddr1_i,
    input  logic [4:0]  raddr2_i,
    output logic [31:0] rdata1_o,
    output logic [31:0] rdata2_o,
    input  logic        we_i,
    input  logic [4:0]  waddr_i,
    input  logic [31:0] wdata_i
);
    edurv32_regfile u_rf (
        .clk_i    (clk_i),
        .raddr1_i (raddr1_i),
        .raddr2_i (raddr2_i),
        .rdata1_o (rdata1_o),
        .rdata2_o (rdata2_o),
        .we_i     (we_i),
        .waddr_i  (waddr_i),
        .wdata_i  (wdata_i)
    );
endmodule
