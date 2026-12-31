// RTL02-002: Parameterized one-hot decoder (default 5-to-32)
module edurv32_decoder #(
    parameter int N = 5,
    parameter int M = (1 << N)
) (
    input  logic [N-1:0] index_i,
    input  logic         enable_i,
    output logic [M-1:0] onehot_o
);
    always_comb begin
        onehot_o = '0;
        if (enable_i)
            onehot_o[index_i] = 1'b1;
    end
endmodule
