// RTL6-005: Machine-Word to ALU Slice (keeps rd as metadata; Ch04 & Ch05 unchanged)
module edurv32_decode_rf_alu_slice (
    input  logic        clk_i,
    input  logic [31:0] instruction_i,
    input  logic        rf_we_i,
    input  logic [4:0]  rf_waddr_i,
    input  logic [31:0] rf_wdata_i,
    output logic [4:0]  rd_meta_o,
    output logic [4:0]  rs1_addr_o,
    output logic [4:0]  rs2_addr_o,
    output logic [31:0] rs1_data_o,
    output logic [31:0] rs2_data_o,
    output logic [3:0]  alu_operation_o,
    output logic        operand_b_is_imm_o,
    output logic        decode_valid_o,
    output logic        decode_illegal_o,
    output logic [31:0] result_o,
    output logic        zero_o,
    output logic        negative_o,
    output logic        carry_o,
    output logic        overflow_o,
    output logic        alu_illegal_o
);
    logic [6:0] opcode, funct7;
    logic [2:0] funct3;

    edurv32_instruction_fields u_fields (
        .instruction_i (instruction_i),
        .opcode_o      (opcode),
        .rd_o          (rd_meta_o),
        .funct3_o      (funct3),
        .rs1_o         (rs1_addr_o),
        .rs2_o         (rs2_addr_o),
        .funct7_o      (funct7)
    );

    edurv32_alu_decode u_dec (
        .opcode_i           (opcode),
        .funct3_i           (funct3),
        .funct7_i           (funct7),
        .alu_operation_o    (alu_operation_o),
        .operand_b_is_imm_o (operand_b_is_imm_o),
        .valid_o            (decode_valid_o),
        .illegal_o          (decode_illegal_o)
    );

    edurv32_rf_alu_slice u_rf_alu (
        .clk_i       (clk_i),
        .rs1_addr_i  (rs1_addr_o),
        .rs2_addr_i  (rs2_addr_o),
        .rf_we_i     (rf_we_i),
        .rf_waddr_i  (rf_waddr_i),
        .rf_wdata_i  (rf_wdata_i),
        .operation_i (alu_operation_o),
        .rs1_data_o  (rs1_data_o),
        .rs2_data_o  (rs2_data_o),
        .result_o    (result_o),
        .zero_o      (zero_o),
        .negative_o  (negative_o),
        .carry_o     (carry_o),
        .overflow_o  (overflow_o),
        .illegal_o   (alu_illegal_o)
    );
endmodule
