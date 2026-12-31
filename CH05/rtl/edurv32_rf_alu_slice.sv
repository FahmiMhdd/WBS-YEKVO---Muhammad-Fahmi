// RTL5-005: Register-File + Frozen Chapter 4 ALU Integration Slice
module edurv32_rf_alu_slice (
    input  logic        clk_i,
    input  logic [4:0]  rs1_addr_i,
    input  logic [4:0]  rs2_addr_i,
    input  logic        rf_we_i,
    input  logic [4:0]  rf_waddr_i,
    input  logic [31:0] rf_wdata_i,
    input  logic [3:0]  operation_i,
    output logic [31:0] rs1_data_o,
    output logic [31:0] rs2_data_o,
    output logic [31:0] result_o,
    output logic        zero_o,
    output logic        negative_o,
    output logic        carry_o,
    output logic        overflow_o,
    output logic        illegal_o
);
    edurv32_regfile u_regfile (
        .clk_i    (clk_i),
        .raddr1_i (rs1_addr_i),
        .raddr2_i (rs2_addr_i),
        .rdata1_o (rs1_data_o),
        .rdata2_o (rs2_data_o),
        .we_i     (rf_we_i),
        .waddr_i  (rf_waddr_i),
        .wdata_i  (rf_wdata_i)
    );

    edurv32_alu u_alu (
        .a_i         (rs1_data_o),
        .b_i         (rs2_data_o),
        .operation_i (operation_i),
        .result_o    (result_o),
        .zero_o      (zero_o),
        .negative_o  (negative_o),
        .carry_o     (carry_o),
        .overflow_o  (overflow_o),
        .illegal_o   (illegal_o)
    );
endmodule
