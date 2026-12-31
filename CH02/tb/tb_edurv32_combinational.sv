module tb_edurv32_combinational;
    logic [31:0] d0, d1, y_mux2;
    logic        sel2;
    logic [4:0]  dec_idx;
    logic        dec_en;
    logic [31:0] dec_oh;
    logic [7:0]  req;
    logic [2:0]  prio_idx;
    logic        prio_v;
    logic [31:0] cmp_a, cmp_b;
    logic        eq_o, ult_o, ugt_o, slt_o, sgt_o;
    logic [4:0]  rs1, rs2, rd, r_idx;
    logic [1:0]  r_sel;
    logic [31:0] r_oh;
    logic        r_ill;

    edurv32_mux2_32 u_mux2 (.d0_i(d0), .d1_i(d1), .sel_i(sel2), .y_o(y_mux2));
    edurv32_decoder #(.N(5), .M(32)) u_dec (.index_i(dec_idx), .enable_i(dec_en), .onehot_o(dec_oh));
    edurv32_priority_enc8 u_prio (.request_i(req), .index_o(prio_idx), .valid_o(prio_v));
    edurv32_compare32 u_cmp (.a_i(cmp_a), .b_i(cmp_b), .eq_o(eq_o), .ult_o(ult_o), .ugt_o(ugt_o), .slt_o(slt_o), .sgt_o(sgt_o));
    edurv32_instruction_field_router u_rtr (
        .rs1_i(rs1), .rs2_i(rs2), .rd_i(rd), .sel_i(r_sel),
        .selected_idx_o(r_idx), .onehot_o(r_oh), .illegal_sel_o(r_ill)
    );

    initial begin
        // 2:1 mux
        d0 = 32'h1111_2222; d1 = 32'hAAAA_BBBB;
        sel2 = 1'b0; #1; assert (y_mux2 === d0) else $fatal(1, "MUX2 sel=0 FAIL");
        sel2 = 1'b1; #1; assert (y_mux2 === d1) else $fatal(1, "MUX2 sel=1 FAIL");

        // 5-to-32 decoder exhaustive
        dec_en = 1'b1;
        for (int i = 0; i < 32; i++) begin
            dec_idx = i[4:0]; #1;
            assert (dec_oh === (32'h1 << i)) else $fatal(1, "DEC FAIL idx=%0d", i);
        end
        dec_en = 1'b0; #1; assert (dec_oh === 32'h0) else $fatal(1, "DEC disable FAIL");

        // 8-input priority encoder exhaustive 256 patterns
        for (int r = 0; r < 256; r++) begin
            req = r[7:0]; #1;
            if (r == 0) assert (!prio_v && prio_idx == 3'd0) else $fatal(1, "PRIO 0 FAIL");
            else begin
                int exp_i = 0;
                for (int b = 7; b >= 0; b--) if ((r >> b) & 1) begin exp_i = b; break; end
                assert (prio_v && prio_idx == exp_i[2:0]) else $fatal(1, "PRIO FAIL req=%b", req);
            end
        end

        // Signed/unsigned boundary comparator check
        cmp_a = 32'hFFFF_FFFF; cmp_b = 32'h0000_0000; #1;
        assert (!eq_o && !ult_o && ugt_o && slt_o && !sgt_o) else $fatal(1, "CMP -1 vs 0 FAIL");
        cmp_a = 32'h8000_0000; cmp_b = 32'h7FFF_FFFF; #1;
        assert (!eq_o && !ult_o && ugt_o && slt_o && !sgt_o) else $fatal(1, "CMP MIN vs MAX FAIL");

        // Instruction field router
        rs1 = 5'd5; rs2 = 5'd12; rd = 5'd7;
        r_sel = 2'd0; #1; assert (r_idx == 5'd5  && r_oh == (32'h1 << 5)  && !r_ill);
        r_sel = 2'd1; #1; assert (r_idx == 5'd12 && r_oh == (32'h1 << 12) && !r_ill);
        r_sel = 2'd2; #1; assert (r_idx == 5'd7  && r_oh == (32'h1 << 7)  && !r_ill);
        r_sel = 2'd3; #1; assert (r_idx == 5'd0  && r_oh == 32'h0         && r_ill);

        $display("PASS: all Chapter 2 combinational blocks verified");
        $finish;
    end
endmodule
