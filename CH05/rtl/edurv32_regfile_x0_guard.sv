// RTL5-003: Architectural x0 write-suppress and zero-read guard helper
module edurv32_regfile_x0_guard (
    input  logic        we_i,
    input  logic [4:0]  waddr_i,
    input  logic [4:0]  raddr_i,
    input  logic [31:0] raw_rdata_i,
    output logic        guarded_we_o,
    output logic [31:0] guarded_rdata_o
);
    assign guarded_we_o    = we_i && (waddr_i != 5'd0);
    assign guarded_rdata_o = (raddr_i == 5'd0) ? 32'h0000_0000 : raw_rdata_i;
endmodule
