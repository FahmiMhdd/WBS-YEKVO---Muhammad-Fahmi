`timescale 1ns/1ps
module tb_edurv32_decode_rf_alu_slice;
    logic        clk_i, rf_we_i;
    logic [31:0] instruction_i, rf_wdata_i, rs1_data_o, rs2_data_o, result_o;
    logic [4:0]  rf_waddr_i, rd_meta_o, rs1_addr_o, rs2_addr_o;
    logic [3:0]  alu_operation_o;
    logic        operand_b_is_imm_o, decode_valid_o, decode_illegal_o;
    logic        zero_o, negative_o, carry_o, overflow_o, alu_illegal_o;

    edurv32_decode_rf_alu_slice dut (.*);

    initial clk_i = 1'b0;
    always #5 clk_i = ~clk_i;

    task automatic write_reg(input logic [4:0] addr, input logic [31:0] data);
        @(negedge clk_i); rf_we_i = 1; rf_waddr_i = addr; rf_wdata_i = data;
        @(posedge clk_i); #1;
        @(negedge clk_i); rf_we_i = 0;
    endtask

    initial begin
        instruction_i = 32'h0; rf_we_i = 0; rf_waddr_i = 0; rf_wdata_i = 0;
        write_reg(5'd5,  32'd7);
        write_reg(5'd12, 32'd11);

        // Anchor ADD x7, x5, x12 -> 0x00C283B3 => result = 18
        instruction_i = 32'h00C2_83B3; #1;
        assert (rs1_addr_o == 5'd5 && rs2_addr_o == 5'd12 && rd_meta_o == 5'd7);
        assert (decode_valid_o && !decode_illegal_o && alu_operation_o == 4'h0);
        assert (rs1_data_o == 32'd7 && rs2_data_o == 32'd11 && result_o == 32'd18);

        // SUB x7, x5, x12 -> 0x40C283B3 => result = -4 (0xFFFFFFFC)
        instruction_i = 32'h40C2_83B3; #1;
        assert (alu_operation_o == 4'h1 && result_o == 32'hFFFF_FFFC);

        $display("PASS: machine-word to ALU trace verified (0x00C283B3 -> 18)");
        $finish;
    end
endmodule
