module tb_edurv32_mask_unit_32;
    logic [31:0] a_i, b_i, result_o;
    logic [1:0]  op_i;

    edurv32_mask_unit_32 dut (.*);

    task automatic check_op(input logic [31:0] a, input logic [31:0] b, input logic [1:0] op);
        logic [31:0] exp;
        begin
            a_i = a; b_i = b; op_i = op;
            case (op)
                2'b00: exp = a & b;
                2'b01: exp = a | b;
                2'b10: exp = a ^ b;
                2'b11: exp = ~a;
                default: exp = 32'b0;
            endcase
            #1;
            assert (result_o === exp)
                else $fatal(1, "MASK32 FAIL op=%b a=%h b=%h obs=%h exp=%h", op, a, b, result_o, exp);
        end
    endtask

    initial begin
        for (int op = 0; op < 4; op++) begin
            check_op(32'h0000_0000, 32'h0000_0000, op[1:0]);
            check_op(32'hFFFF_FFFF, 32'hFFFF_FFFF, op[1:0]);
            check_op(32'hAAAA_AAAA, 32'h5555_5555, op[1:0]);
            check_op(32'h0000_0001, 32'h8000_0000, op[1:0]);
        end
        for (int i = 0; i < 64; i++) begin
            check_op($urandom, $urandom, i[1:0]);
        end
        $display("PASS: mask_unit_32 verified");
        $finish;
    end
endmodule
