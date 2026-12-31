// RTL6-002: RV32I Immediate Generator (Book Ch06 Section 6.3.3)
module edurv32_imm_gen (
    input  logic [31:0] instruction_i,
    input  logic [2:0]  imm_kind_i,
    output logic [31:0] imm_o,
    output logic        illegal_kind_o
);
    localparam logic [2:0]
        IMM_I = 3'd0,
        IMM_S = 3'd1,
        IMM_B = 3'd2,
        IMM_U = 3'd3,
        IMM_J = 3'd4;

    always_comb begin
        imm_o          = 32'b0;
        illegal_kind_o = 1'b0;

        unique case (imm_kind_i)
            IMM_I: imm_o = {{20{instruction_i[31]}}, instruction_i[31:20]};
            IMM_S: imm_o = {{20{instruction_i[31]}}, instruction_i[31:25], instruction_i[11:7]};
            IMM_B: imm_o = {{19{instruction_i[31]}}, instruction_i[31], instruction_i[7],
                            instruction_i[30:25], instruction_i[11:8], 1'b0};
            IMM_U: imm_o = {instruction_i[31:12], 12'b0};
            IMM_J: imm_o = {{11{instruction_i[31]}}, instruction_i[31], instruction_i[19:12],
                            instruction_i[20], instruction_i[30:21], 1'b0};
            default: begin
                imm_o          = 32'b0;
                illegal_kind_o = 1'b1;
            end
        endcase
    end
endmodule
