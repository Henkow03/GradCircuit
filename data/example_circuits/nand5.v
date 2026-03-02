module circuit (N1,N2,N3, N4, N5, N6);

input N1,N2,N3,N4,N5;

output N6;

nand NAND5_1(N6, N1, N2, N3, N4, N5);

endmodule