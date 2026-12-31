// Chapter 2 Integrated Mini Project: Instruction Field Router
module edurv32_instruction_field_router (
    input  logic [4:0]  rs1_i,
    input  logic [4:0]  rs2_i,
    input  logic [4:0]  rd_i,
    input  logic [1:0]  sel_i,
    output logic [4:0]  selected_idx_o,
    output logic [31:0] onehot_o,
    output logic        illegal_sel_o
);
    always_comb begin
        selected_idx_o = 5'd0;
        illegal_sel_o  = 1'b0;
        unique case (sel_i)
            2'b00: selected_idx_o = rs1_i;
            2'b01: selected_idx_o = rs2_i;
            2'b10: selected_idx_o = rd_i;
            default: begin
                selected_idx_o = 5'd0;
                illegal_sel_o  = 1'b1;
            end
        endcase
    end

    edurv32_decoder #(.N(5), .M(32)) u_dec (
        .index_i  (selected_idx_o),
        .enable_i (~illegal_sel_o),
        .onehot_o (onehot_o)
    );
endmodule
