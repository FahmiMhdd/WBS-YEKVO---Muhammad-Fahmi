`timescale 1ns/1ps
module tb_edurv32_sequential;
    logic clk_i, reset_i, en_i, dir_up_i;
    logic [31:0] reg_d, reg_q;
    logic [3:0]  cnt4_q;
    logic [3:0]  ud_q;
    logic        async_i, sync_o;
    logic        start_i, ld_done_i, ex_done_i;
    logic        ld_en_o, ex_en_o, done_o;
    logic [1:0]  seq_state_o;

    edurv32_reg_param #(.WIDTH(32)) u_reg (.clk_i(clk_i), .reset_i(reset_i), .enable_i(en_i), .d_i(reg_d), .q_o(reg_q));
    edurv32_counter   #(.WIDTH(4))  u_cnt (.clk_i(clk_i), .reset_i(reset_i), .enable_i(en_i), .count_o(cnt4_q));
    edurv32_updown_counter #(.WIDTH(4)) u_ud (.clk_i(clk_i), .reset_i(reset_i), .enable_i(en_i), .dir_up_i(dir_up_i), .count_o(ud_q));
    edurv32_sync2 u_sync (.clk_i(clk_i), .reset_i(reset_i), .async_i(async_i), .sync_o(sync_o));
    edurv32_control_sequencer u_seq (
        .clk_i(clk_i), .reset_i(reset_i), .start_i(start_i),
        .load_complete_i(ld_done_i), .execute_complete_i(ex_done_i),
        .load_enable_o(ld_en_o), .execute_enable_o(ex_en_o),
        .done_o(done_o), .state_o(seq_state_o)
    );

    initial clk_i = 1'b0;
    always #5 clk_i = ~clk_i;

    initial begin
        reset_i = 1'b1; en_i = 1'b0; dir_up_i = 1'b1; reg_d = 32'd0; async_i = 1'b0;
        start_i = 1'b0; ld_done_i = 1'b0; ex_done_i = 1'b0;
        repeat (2) @(posedge clk_i); #1;
        assert (reg_q == 32'd0 && cnt4_q == 4'd0 && ud_q == 4'd0 && seq_state_o == 2'd0)
            else $fatal(1, "Reset failed");

        // Capture & hold test
        reset_i = 1'b0; en_i = 1'b1; reg_d = 32'h1234_5678;
        @(posedge clk_i); #1;
        assert (reg_q == 32'h1234_5678) else $fatal(1, "Capture failed");
        en_i = 1'b0; reg_d = 32'hDEAD_BEEF;
        @(posedge clk_i); #1;
        assert (reg_q == 32'h1234_5678) else $fatal(1, "Hold failed");

        // Control sequencer full cycle
        start_i = 1'b1; @(posedge clk_i); #1;
        assert (ld_en_o && !ex_en_o && !done_o) else $fatal(1, "Expected LOAD");
        start_i = 1'b0; @(posedge clk_i); #1;
        assert (ld_en_o) else $fatal(1, "Expected LOAD hold");
        ld_done_i = 1'b1; @(posedge clk_i); #1;
        assert (ex_en_o && !ld_en_o && !done_o) else $fatal(1, "Expected EXECUTE");
        ld_done_i = 1'b0; ex_done_i = 1'b1; @(posedge clk_i); #1;
        assert (done_o && !ld_en_o && !ex_en_o) else $fatal(1, "Expected DONE");
        ex_done_i = 1'b0; @(posedge clk_i); #1;
        assert (seq_state_o == 2'd0) else $fatal(1, "Expected return to IDLE");

        // Sync2 latency check (2 cycles)
        async_i = 1'b1;
        @(posedge clk_i); #1; assert (sync_o == 1'b0) else $fatal(1, "sync2 must delay >= 2 cycles");
        @(posedge clk_i); #1; assert (sync_o == 1'b1) else $fatal(1, "sync2 failed to assert");

        // Up/down zero decrement wrap
        reset_i = 1'b1; @(posedge clk_i); #1;
        reset_i = 1'b0; en_i = 1'b1; dir_up_i = 1'b0;
        @(posedge clk_i); #1; assert (ud_q == 4'hF) else $fatal(1, "Up/down zero decrement wrap FAIL");

        $display("PASS: Chapter 3 sequential blocks verified");
        $finish;
    end
endmodule
