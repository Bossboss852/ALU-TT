/*
 * Copyright (c) 2024 Your Name
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none

module tt_um_alu_bossboss852 (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);
  assign uio_oe = 8'b0;
  reg [31:0] operand1;
  reg [31:0] operand2;
  reg [3:0] op_code;
  wire [31:0] result;
  reg [31:8] held_result;
  wire zero;
  reg held_zero;
  reg [2:0] counter;
  reg [7:0] uo_out1;
  assign uo_out = uo_out1;
  
  alu alu1 (
    .operand1(operand1),
    .operand2(operand2),
    .opcode(op_code),
    .result(result),
    .zero(zero)
  );

  always @(posedge clk or negedge rst_n) begin
    if (~rst_n) begin
      operand1 <= 32'd0;
      operand2 <= 32'd0;
      op_code <= 4'd0;
      held_result <= 24'd0;
      counter <= 3'd0;
      uo_out1 <= 8'd0;
      held_zero <= 1'b0;
    end else begin
      counter[0] <= ~counter[2]&~counter[0];
      counter[1] <= counter[1]^counter[0];
      counter[2] <= counter[1]&counter[0];
      case (counter)
        3'b000 : begin
          held_result <= result[31:8];
          held_zero <= zero;
          operand1[15:0] <= {ui_in, uio_in};
          uo_out1 <= result[7:0];
        end
        3'b001 : begin
          operand1[31:16] <= {ui_in, uio_in};
          uo_out1 <= held_result[15:8];
        end
        3'b010 : begin
          operand2[15:0] <= {ui_in, uio_in};
          uo_out1 <= held_result[23:16];
        end
        3'b011 : begin
          operand2[31:16] <= {ui_in, uio_in};
          uo_out1 <= held_result[31:24];
        end
        3'b100 : begin
          op_code <= ui_in[3:0];
          uo_out1 <= {7'b0, held_zero};
        end
        default: uo_out1 <= 8'b0;
      endcase
    end
  end

  // List all unused inputs to prevent warnings
  wire _unused = &{ena, 1'b0};
  assign uio_out = 8'b0;
endmodule
