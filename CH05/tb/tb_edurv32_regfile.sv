`timescale 1ns/1ps
module tb_edurv32_regfile;
    logic        clk_i;
    logic [4:0]  raddr1_i, raddr2_i, waddr_i;
    logic [31:0] rdata1_o, rdata2_o, wdata_i;
    logic        we_i;
    logic [31:0] model [0:31];
    int unsigned errors;

    edurv32_regfile dut (.*);

    initial clk_i = 1'b0;
    always #5 clk_i = ~clk_i;

    task automatic check_equal(input logic [31:0] actual, input logic [31:0] expected, input string message);
        if (actual !== expected) begin
            $error("%s: expected=%08h actual=%08h", message, expected, actual);
            errors++;
        end
    endtask

    task automatic write_reg(input logic [4:0] addr, input logic [31:0] data);
        @(negedge clk_i);
        we_i = 1'b1; waddr_i = addr; wdata_i = data;
        @(posedge clk_i); #1;
        if (addr != 5'd0) model[addr] = data;
        @(negedge clk_i);
        we_i = 1'b0;
    endtask

    task automatic check_current_reads;
        logic [31:0] e1, e2;
        e1 = (raddr1_i == 5'd0) ? 32'h0 : model[raddr1_i];
        e2 = (raddr2_i == 5'd0) ? 32'h0 : model[raddr2_i];
        check_equal(rdata1_o, e1, "read port 1");
        check_equal(rdata2_o, e2, "read port 2");
    endtask

    initial begin
        errors = 0;
        raddr1_i = 0; raddr2_i = 0; we_i = 0; waddr_i = 0; wdata_i = 0; model[0] = 0;
        #1;
        check_equal(rdata1_o, 32'h0, "x0 port 1");
        check_equal(rdata2_o, 32'h0, "x0 port 2");

        write_reg(5'd5,  32'h1234_5678);
        write_reg(5'd12, 32'hCAFE_BABE);
        raddr1_i = 5'd5; raddr2_i = 5'd12; #1; check_current_reads();
        raddr1_i = 5'd12; raddr2_i = 5'd12; #1; check_current_reads();

        write_reg(5'd0, 32'hDEAD_BEEF);
        raddr1_i = 5'd0; raddr2_i = 5'd0; #1; check_current_reads();

        write_reg(5'd7, 32'h1111_1111);
        @(negedge clk_i);
        raddr1_i = 5'd7; raddr2_i = 5'd7; we_i = 1'b1; waddr_i = 5'd7; wdata_i = 32'hA5A5_5A5A;
        #1; check_equal(rdata1_o, 32'h1111_1111, "collision before edge");
        @(posedge clk_i); model[7] = 32'hA5A5_5A5A; #1;
        check_equal(rdata1_o, 32'hA5A5_5A5A, "collision after edge");

        for (int i = 1; i < 32; i++) write_reg(i[4:0], 32'h1000_0000 + i);
        repeat (1000) begin
            @(negedge clk_i);
            raddr1_i = $urandom_range(31, 0);
            raddr2_i = $urandom_range(31, 0);
            we_i     = $urandom_range(1, 0);
            waddr_i  = $urandom_range(31, 0);
            wdata_i  = $urandom;
            #1; check_current_reads();
            @(posedge clk_i);
            if (we_i && (waddr_i != 5'd0)) model[waddr_i] = wdata_i;
            #1; check_current_reads();
        end

        if (errors == 0) $display("PASS: register-file verification complete.");
        else $fatal(1, "FAIL: %0d mismatches detected.", errors);
        $finish;
    end
endmodule
