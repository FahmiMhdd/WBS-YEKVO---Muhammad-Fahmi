// SystemVerilog Assertions for EduRV-32 Register File (Book Ch05 Section 5.6.1)
module edurv32_regfile_sva (
    input logic        clk_i,
    input logic [4:0]  raddr1_i,
    input logic [4:0]  raddr2_i,
    input logic [31:0] rdata1_o,
    input logic [31:0] rdata2_o,
    input logic        we_i,
    input logic [4:0]  waddr_i
);
    property p_x0_read_port1;
        @(posedge clk_i) (raddr1_i == 5'd0) |-> (rdata1_o == 32'h0000_0000);
    endproperty

    property p_x0_read_port2;
        @(posedge clk_i) (raddr2_i == 5'd0) |-> (rdata2_o == 32'h0000_0000);
    endproperty

    a_x0_read_port1: assert property (p_x0_read_port1);
    a_x0_read_port2: assert property (p_x0_read_port2);
    a_known_controls: assert property (
        @(posedge clk_i) !$isunknown({we_i, waddr_i, raddr1_i, raddr2_i})
    );
endmodule
