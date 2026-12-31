// RTL3-004: Up/Down counter (priority: reset_i > enable_i > dir_up_i)
module edurv32_updown_counter #(
    parameter int WIDTH = 8
) (
    input  logic             clk_i,
    input  logic             reset_i,
    input  logic             enable_i,
    input  logic             dir_up_i,
    output logic [WIDTH-1:0] count_o
);
    always_ff @(posedge clk_i) begin
        if (reset_i)
            count_o <= '0;
        else if (enable_i) begin
            if (dir_up_i)
                count_o <= count_o + {{(WIDTH-1){1'b0}}, 1'b1};
            else
                count_o <= count_o - {{(WIDTH-1){1'b0}}, 1'b1};
        end
    end
endmodule
