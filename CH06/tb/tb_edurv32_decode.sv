module tb_edurv32_decode;
    logic [31:0] inst, imm_o;
    logic [2:0]  imm_kind_i, funct3_o;
    logic [6:0]  opcode_o, funct7_o;
    logic [4:0]  rd_o, rs1_o, rs2_o;
    logic        illegal_kind_o;
    logic [3:0]  alu_op_o;
    logic        op_b_imm_o, valid_o, ill_o;

    edurv32_instruction_fields u_fld (
        .instruction_i(inst), .opcode_o(opcode_o), .rd_o(rd_o),
        .funct3_o(funct3_o), .rs1_o(rs1_o), .rs2_o(rs2_o), .funct7_o(funct7_o)
    );
    edurv32_imm_gen u_imm (
        .instruction_i(inst), .imm_kind_i(imm_kind_i), .imm_o(imm_o), .illegal_kind_o(illegal_kind_o)
    );
    edurv32_alu_decode u_dec (
        .opcode_i(opcode_o), .funct3_i(funct3_o), .funct7_i(funct7_o),
        .alu_operation_o(alu_op_o), .operand_b_is_imm_o(op_b_imm_o),
        .valid_o(valid_o), .illegal_o(ill_o)
    );

    initial begin
        // Anchor ADD: 0x00C283B3
        inst = 32'h00C2_83B3; imm_kind_i = 3'd0; #1;
        assert (opcode_o == 7'h33 && rd_o == 5'd7 && rs1_o == 5'd5 && rs2_o == 5'd12 && funct3_o == 3'd0 && funct7_o == 7'd0);
        assert (valid_o && !ill_o && !op_b_imm_o && alu_op_o == 4'h0);

        // Anchor SUB: 0x40C283B3
        inst = 32'h40C2_83B3; #1;
        assert (valid_o && !ill_o && alu_op_o == 4'h1);

        // I/S/B/U/J immediate checks
        inst = 32'hFFF2_8293; imm_kind_i = 3'd0; #1; assert (imm_o == 32'hFFFF_FFFF && !illegal_kind_o);
        inst = 32'h0011_2223; imm_kind_i = 3'd1; #1; assert (imm_o == 32'h0000_0004 && !illegal_kind_o);
        inst = 32'h0020_8463; imm_kind_i = 3'd2; #1; assert (imm_o == 32'h0000_0008 && !imm_o[0]);
        inst = 32'h1234_52B7; imm_kind_i = 3'd3; #1; assert (imm_o == 32'h1234_5000);
        inst = 32'h0080_00EF; imm_kind_i = 3'd4; #1; assert (imm_o == 32'h0000_0008 && !imm_o[0]);
        imm_kind_i = 3'd5; #1; assert (illegal_kind_o && imm_o == 32'h0);

        // Malformed SLLI vs Non-arithmetic LOAD
        inst = 32'h4012_9293; imm_kind_i = 3'd0; #1; assert (!valid_o && ill_o);
        inst = 32'h0001_2083; #1; assert (!valid_o && !ill_o);

        $display("PASS: Chapter 6 decode blocks verified");
        $finish;
    end
endmodule
