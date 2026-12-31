module tb_edurv32_logic_unit;
    logic a_i, b_i;
    logic and_o, or_o, xor_o, not_a_o, nand_o, nor_o, xnor_o;

    edurv32_logic_unit dut (.*);

    initial begin
        for (int v = 0; v < 4; v++) begin
            {a_i, b_i} = v[1:0];
            #1;
            assert (and_o   === (a_i & b_i))    else $fatal(1, "AND mismatch v=%0d", v);
            assert (or_o    === (a_i | b_i))    else $fatal(1, "OR mismatch v=%0d", v);
            assert (xor_o   === (a_i ^ b_i))    else $fatal(1, "XOR mismatch v=%0d", v);
            assert (not_a_o === (~a_i))         else $fatal(1, "NOT mismatch v=%0d", v);
            assert (nand_o  === ~(a_i & b_i))   else $fatal(1, "NAND mismatch v=%0d", v);
            assert (nor_o   === ~(a_i | b_i))   else $fatal(1, "NOR mismatch v=%0d", v);
            assert (xnor_o  === ~(a_i ^ b_i))   else $fatal(1, "XNOR mismatch v=%0d", v);
        end
        $display("PASS: all 4 input combinations verified for extended logic unit");
        $finish;
    end
endmodule
