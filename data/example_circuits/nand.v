module circuit (A,B,Y);

input A,B;

output Y;

nand NAND2(Y, A, B);

endmodule