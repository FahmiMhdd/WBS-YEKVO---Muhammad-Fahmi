`timescale 1ns/1ps
module tb_edurv32_rf_alu_slice;
    logic        clk_i, rf_we_i;
    logic [4:0]  rs1_addr_i, rs2_addr_i, rf_waddr_i;
    logic [31:0] rf_wdata_i, rs1_data_o, rs2_data_o, result_o;
    logic [3:0]  operation_i;
    logic        zero_o, negative_o, carry_o, overflow_o, illegal_o;

    edurv32_rf_alu_slice dut (.*);

    initial clk_i = 1'b0;
    always #5 clk_i = ~clk_i;

    task automatic write_reg(input logic [4:0] addr, input logic [31:0] data);
        @(negedge clk_i); rf_we_i = 1; rf_waddr_i = addr; rf_wdata_i = data;
        @(posedge clk_i); #1;
        @(negedge clk_i); rf_we_i = 0;
    endtask

    initial begin
        rs1_addr_i = 0; rs2_addr_i = 0; rf_we_i = 0; rf_waddr_i = 0; rf_wdata_i = 0; operation_i = 0;
        write_reg(5'd1,  32'h0000_0005);
        write_reg(5'd2,  32'h0000_0003);
        write_reg(5'd3,  32'hFFFF_FFFF);
        write_reg(5'd4,  32'h8000_0000);
        write_reg(5'd10, 32'h0000_0020);
        write_reg(5'd11, 32'h0000_0004);

        rs1_addr_i = 5'd1; rs2_addr_i = 5'd2; operation_i = 4'h0; #1; assert (result_o == 32'h8);
        rs1_addr_i = 5'd4; rs2_addr_i = 5'd11; operation_i = 4'h7; #1; assert (result_o == 32'hF800_0000);
        rs1_addr_i = 5'd3; rs2_addr_i = 5'd1; operation_i = 4'h8; #1; assert (result_o == 32'h1);
        rs1_addr_i = 5'd3; rs2_addr_i = 5'd1; operation_i = 4'h9; #1; assert (result_o == 32'h0);
        rs1_addr_i = 5'd0; rs2_addr_i = 5'd1; operation_i = 4'h0; #1; assert (result_o == 32'h5);
        operation_i = 4'hF; #1; assert (illegal_o && result_o == 32'h0);
        $display("PASS: register-file/ALU integration slice verified");
        $finish;
    end
endmodule
