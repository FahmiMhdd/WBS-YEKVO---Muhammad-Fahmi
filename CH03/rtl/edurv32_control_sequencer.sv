// Chapter 3 Mini Project: Verified Control Sequencer (IDLE-LOAD-EXECUTE-DONE, Moore outputs)
module edurv32_control_sequencer (
    input  logic       clk_i,
    input  logic       reset_i,
    input  logic       start_i,
    input  logic       load_complete_i,
    input  logic       execute_complete_i,
    output logic       load_enable_o,
    output logic       execute_enable_o,
    output logic       done_o,
    output logic [1:0] state_o
);
    typedef enum logic [1:0] {
        IDLE    = 2'd0,
        LOAD    = 2'd1,
        EXECUTE = 2'd2,
        DONE    = 2'd3
    } state_t;

    state_t state_q, state_d;

    always_ff @(posedge clk_i) begin
        if (reset_i)
            state_q <= IDLE;
        else
            state_q <= state_d;
    end

    always_comb begin
        state_d = state_q;
        unique case (state_q)
            IDLE:    if (start_i)            state_d = LOAD;
            LOAD:    if (load_complete_i)    state_d = EXECUTE;
            EXECUTE: if (execute_complete_i) state_d = DONE;
            DONE:                            state_d = IDLE;
            default:                         state_d = IDLE;
        endcase
    end

    always_comb begin
        load_enable_o    = (state_q == LOAD);
        execute_enable_o = (state_q == EXECUTE);
        done_o           = (state_q == DONE);
        state_o          = state_q;
    end
endmodule
