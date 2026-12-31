// RTL02-001: Parameterized MUX with deterministic safe zero + illegal_sel_o
module edurv32_mux_param #(
    parameter int WIDTH      = 32,
    parameter int NUM_INPUTS = 3,
    parameter int SEL_WIDTH  = (NUM_INPUTS <= 1) ? 1 : $clog2(NUM_INPUTS)
) (
    input  logic [NUM_INPUTS*WIDTH-1:0] data_i,
    input  logic [SEL_WIDTH-1:0]        sel_i,
    output logic [WIDTH-1:0]            y_o,
    output logic                        illegal_sel_o
);
    initial begin
        if (WIDTH <= 0 || NUM_INPUTS < 2)
            $fatal(1, "Invalid parameters: WIDTH=%0d NUM_INPUTS=%0d", WIDTH, NUM_INPUTS);
    end

    always_comb begin
        y_o           = '0;
        illegal_sel_o = 1'b1;
        if (int'(sel_i) < NUM_INPUTS) begin
            y_o           = data_i[int'(sel_i)*WIDTH +: WIDTH];
            illegal_sel_o = 1'b0;
        end
    end
endmodule
