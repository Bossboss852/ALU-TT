`default_nettype none

module full_adder (
    input wire addend1,
    input wire addend2,
    input wire carryin,
    output wire carryout,
    output wire sum
);
  wire temp;

  assign temp = addend1 ^ addend2;
  assign sum  = temp ^ carryin;
  assign carryout = (addend1&addend2)|(temp & carryin);


endmodule
