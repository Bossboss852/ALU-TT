`default_nettype none

module srl (
    input wire [31:0] operand1,
    input wire [31:0] shift2,
    output wire [31:0] result
);

  wire [31:0] first_gate;
  wire [31:0] second_gate;
  wire [31:0] third_gate;
  wire [31:0] fourth_gate;
  assign first_gate = shift2[4] ? {16'b0, operand1[31:16]} : operand1;
  assign second_gate = shift2[3] ? {8'b0, first_gate[31:8]} : first_gate;
  assign third_gate = shift2[2] ? {4'b0, second_gate[31:4]} : second_gate;
  assign fourth_gate = shift2[1] ? {2'b0, third_gate[31:2]} : third_gate;
  assign result = shift2[0] ? {1'b0, fourth_gate[31:1]} : fourth_gate;

endmodule