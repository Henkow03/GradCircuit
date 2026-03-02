module circuit (I1,I2,I3, I4, O1);

input I1,I2,I3,I4;

output O1;

wire W1,W2;

nand NAND2_1(W1, I1, I2);
nand NAND2_2(W2, I3, I4);
nand NAND2_3(O1, W1, W2);

endmodule