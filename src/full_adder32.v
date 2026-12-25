`default_nettype none

module full_adder32 (
    input wire [31:0] addend1,
    input wire [31:0] addend2,
    input wire carryin,
    output wire carryout,
    output wire [31:0] sum
);
  wire [32:0] carries;
  assign carries[0] = carryin;
  assign carryout = carries[32];
  genvar i;
  generate
    for (i=0; i<32; i++) begin
      full_adder fa (
      .addend1(addend1[i]),
      .addend2(addend2[i]),
      .carryin(carries[i]),
      .carryout(carries[i+1]),
      .sum(sum[i])
      );
    end
  endgenerate

endmodule
