`default_nettype none

module alu (
    input wire [31:0] operand1,
    input wire [31:0] operand2,
    input wire [3:0] opcode,
    output reg [31:0] result,
    output reg zero
);

  wire [31:0] operand2_effective;
  wire [31:0] next_sum;
  wire [31:0] next_sub;
  wire [31:0] next_sll;
  // shift left logical, fills empty bits with zeros
  wire next_slt;
  // signed less than 
  wire next_sltu;
  // unsigned less than
  wire [31:0] next_srl;
  // shift right logical
  wire [31:0] next_sra;
  // shift right arithmetic (keeps sign)
  wire [31:0] next_or;
  wire [31:0] next_and;
  wire [31:0] next_xor;
  wire [31:0] fa_out;
  wire op1_sign;
  wire op2_sign;
  wire posposslt;
  wire fa_carry;
  wire carryin;
  full_adder32 fa (
    .addend1(operand1),
    .addend2(operand2_effective),
    .carryin(carryin),
    .carryout(fa_carry),
    .sum(fa_out)
  );

  sll sll1 (
    .operand1(operand1),
    .shift2(operand2),
    .result(next_sll)
  );

  sra sra1 (
    .operand1(operand1),
    .shift2(operand2),
    .result(next_sra)
  );

  srl srl1 (
    .operand1(operand1),
    .shift2(operand2),
    .result(next_srl)
  );

  assign op1_sign = operand1[31];
  assign op2_sign = operand2[31];
  assign posposslt = fa_out[31] ? 1'b1 : 1'b0;

  assign operand2_effective = (opcode == 4'b0001 | opcode == 4'b0011 | opcode == 4'b0100)
                            ? ~operand2
                            : operand2;
  
  assign carryin = (opcode == 4'b0001 | opcode == 4'b0011 | opcode == 4'b0100)
                            ? 1'b1
                            : 1'b0;


  assign next_sub = fa_out;
  assign next_sum = fa_out;
  assign next_slt = (~(op1_sign ^ op2_sign)) ? posposslt : 
                    (op1_sign & ~op2_sign)   ? 1'b1 : 1'b0;
  assign next_sltu = ~fa_carry;
  assign next_xor = operand1 ^ operand2;
  assign next_or = operand1 | operand2;
  assign next_and = operand1 & operand2;

  always @(*) begin
    case (opcode)
      4'b0000: result = next_sum; zero = (next_sum == 32'b0);
      4'b0001: result = next_sub; zero = (next_sub == 32'b0);
      4'b0010: result = next_sll; zero = (next_sll == 32'b0);
      4'b0011: result = next_slt; zero = (next_slt == 1'b0);
      4'b0100: result = next_sltu; zero = (next_sltu == 1'b0);
      4'b0101: result = next_xor; zero = (next_xor == 32'b0);
      4'b0110: result = next_srl; zero = (next_srl == 32'b0);
      4'b0111: result = next_sra; zero = (next_sra == 32'b0);
      4'b1000: result = next_or; zero = (next_or == 32'b0);
      4'b1001: result = next_and; zero = (next_and == 32'b0);
      default: result = 32'b0; zero = 1'b1;
    endcase
  end
endmodule
