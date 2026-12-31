module and_gate_tb;
    logic a;
    logic b;
    logic y;

    and_gate dut (
        .a_i(a),
        .b_i(b),
        .y_o(y)
    );

    task automatic check(
        input logic ta,
        input logic tb,
        input logic expected
    );
        begin
            a = ta;
            b = tb;
            #1;
            if (y !== expected) begin
                $error("FAIL a=%0b b=%0b y=%0b expected=%0b", a, b, y, expected);
                $fatal(1, "PASS-FAIL-PASS defect detected");
            end
        end
    endtask

    initial begin
        check(0, 0, 0);
        check(0, 1, 0);
        check(1, 0, 0);
        check(1, 1, 1);
        $display("PASS: all 4 AND-gate combinations verified");
        $finish;
    end
endmodule
