module tb_edurv32_bitfield_mask;
    logic [31:0] word_i, mask_i, masked_o;
    logic        nonzero_o;

    edurv32_bitfield_mask #(.WIDTH(32)) dut (.*);

    task automatic check_mask(input logic [31:0] w, input logic [31:0] m);
        logic [31:0] exp_m;
        logic        exp_nz;
        begin
            word_i = w; mask_i = m;
            exp_m  = w & m;
            exp_nz = |exp_m;
            #1;
            assert (masked_o === exp_m && nonzero_o === exp_nz)
                else $fatal(1, "BITFIELD FAIL w=%h m=%h obs=%h/%b exp=%h/%b", w, m, masked_o, nonzero_o, exp_m, exp_nz);
        end
    endtask

    initial begin
        // Low 7-bit opcode mask on RISC-V anchor words
        check_mask(32'h0031_00B3, 32'h0000_007F);
        check_mask(32'hFFF2_8293, 32'h0000_007F);
        check_mask(32'h0000_0013, 32'h0000_007F);
        // 100 deterministic pseudorandom pairs
        for (int i = 0; i < 100; i++) begin
            check_mask($urandom, $urandom);
        end
        $display("PASS: bitfield_mask verified (103 vectors)");
        $finish;
    end
endmodule
