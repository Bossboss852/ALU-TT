`default_nettype none

module complement2 (
    input wire [31:0] operand,
    output wire [31:0] out
);

  full_adder32 facomp (
    .addend1(~operand),
    .addend2(32'd1),
    .carryin(1'b0),
    .carryout(),
    .sum(out)
  );

endmodule