// RTL3-003: Parameterized enabled up-counter
module edurv32_counter #(
    parameter int WIDTH = 32
) (
    input  logic             clk_i,
    input  logic             reset_i,
    input  logic             enable_i,
    output logic [WIDTH-1:0] count_o
);
    always_ff @(posedge clk_i) begin
        if (reset_i)
            count_o <= '0;
        else if (enable_i)
            count_o <= count_o + {{(WIDTH-1){1'b0}}, 1'b1};
    end
endmodule
