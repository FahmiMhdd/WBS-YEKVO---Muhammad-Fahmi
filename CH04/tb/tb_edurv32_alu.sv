module tb_edurv32_alu;
    logic [31:0] a_i, b_i, result_o;
    logic [3:0]  operation_i;
    logic        zero_o, negative_o, carry_o, overflow_o, illegal_o;

    edurv32_alu dut (.*);

    task automatic check_case(
        input logic [31:0] a, b,
        input logic [3:0]  op,
        input logic [31:0] exp_r,
        input logic        exp_z, exp_n, exp_c, exp_v, exp_ill
    );
        begin
            a_i = a; b_i = b; operation_i = op;
            #1;
            if ({result_o, zero_o, negative_o, carry_o, overflow_o, illegal_o} !==
                {exp_r, exp_z, exp_n, exp_c, exp_v, exp_ill}) begin
                $error("ALU mismatch a=%h b=%h op=%h", a, b, op);
                $error("  actual: r=%h z=%b n=%b c=%b v=%b ill=%b", result_o, zero_o, negative_o, carry_o, overflow_o, illegal_o);
                $error("  expect: r=%h z=%b n=%b c=%b v=%b ill=%b", exp_r, exp_z, exp_n, exp_c, exp_v, exp_ill);
                $fatal(1, "ALU FAIL");
            end
        end
    endtask

    initial begin
        // Carry vs Overflow separation
        check_case(32'hFFFF_FFFF, 32'h0000_0001, 4'h0, 32'h0000_0000, 1, 0, 1, 0, 0);
        check_case(32'h7FFF_FFFF, 32'h0000_0001, 4'h0, 32'h8000_0000, 0, 1, 0, 1, 0);
        check_case(32'h8000_0000, 32'h0000_0001, 4'h1, 32'h7FFF_FFFF, 0, 0, 1, 1, 0);
        check_case(32'h0000_0000, 32'h0000_0001, 4'h1, 32'hFFFF_FFFF, 0, 1, 0, 0, 0);
        // Logic
        check_case(32'hF0F0_1234, 32'h0FF0_FFFF, 4'h2, 32'h00F0_1234, 0, 0, 0, 0, 0);
        check_case(32'hF000_0000, 32'h0000_000F, 4'h3, 32'hF000_000F, 0, 1, 0, 0, 0);
        check_case(32'hAAAA_AAAA, 32'hFFFF_FFFF, 4'h4, 32'h5555_5555, 0, 0, 0, 0, 0);
        // Shifts (low 5 bits b[4:0])
        check_case(32'h8000_0000, 32'h1234_5621, 4'h5, 32'h0000_0000, 1, 0, 0, 0, 0);
        check_case(32'h8000_0000, 32'h1234_5621, 4'h6, 32'h4000_0000, 0, 0, 0, 0, 0);
        check_case(32'h8000_0000, 32'h1234_5621, 4'h7, 32'hC000_0000, 0, 1, 0, 0, 0);
        // Signed vs Unsigned compare
        check_case(32'hFFFF_FFFF, 32'h0000_0001, 4'h8, 32'h0000_0001, 0, 0, 0, 0, 0);
        check_case(32'hFFFF_FFFF, 32'h0000_0001, 4'h9, 32'h0000_0000, 1, 0, 0, 0, 0);
        // Illegal codes A..F
        for (int op = 10; op < 16; op++) begin
            check_case(32'h1234_5678, 32'h8765_4321, op[3:0], 32'h0, 1, 0, 0, 0, 1);
        end
        $display("PASS: EduRV-32 ALU directed, boundary, shift, signedness, and illegal checks verified");
        $finish;
    end
endmodule
