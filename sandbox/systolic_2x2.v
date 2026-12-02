module systolic_2x2 #(
    parameter DATA_W = 8,
    parameter ACC_W  = 20
) (
    input  wire                     clk,
    input  wire                     rst,
    input  wire                     clear_acc,
    input  wire signed [DATA_W-1:0] a0_in,
    input  wire signed [DATA_W-1:0] a1_in,
    input  wire signed [DATA_W-1:0] b0_in,
    input  wire signed [DATA_W-1:0] b1_in,
    output wire signed [ACC_W-1:0]  c00,
    output wire signed [ACC_W-1:0]  c01,
    output wire signed [ACC_W-1:0]  c10,
    output wire signed [ACC_W-1:0]  c11
);
    wire signed [DATA_W-1:0] a0_to_01, a0_to_end;
    wire signed [DATA_W-1:0] a1_to_11, a1_to_end;
    wire signed [DATA_W-1:0] b0_to_10, b0_to_end;
    wire signed [DATA_W-1:0] b1_to_11, b1_to_end;

    mac_pe #(.DATA_W(DATA_W), .ACC_W(ACC_W)) pe00 (
        .clk(clk), .rst(rst), .clear_acc(clear_acc),
        .a_in(a0_in), .b_in(b0_in),
        .a_out(a0_to_01), .b_out(b0_to_10),
        .acc_out(c00)
    );

    mac_pe #(.DATA_W(DATA_W), .ACC_W(ACC_W)) pe01 (
        .clk(clk), .rst(rst), .clear_acc(clear_acc),
        .a_in(a0_to_01), .b_in(b1_in),
        .a_out(a0_to_end), .b_out(b1_to_11),
        .acc_out(c01)
    );

    mac_pe #(.DATA_W(DATA_W), .ACC_W(ACC_W)) pe10 (
        .clk(clk), .rst(rst), .clear_acc(clear_acc),
        .a_in(a1_in), .b_in(b0_to_10),
        .a_out(a1_to_11), .b_out(b0_to_end),
        .acc_out(c10)
    );

    mac_pe #(.DATA_W(DATA_W), .ACC_W(ACC_W)) pe11 (
        .clk(clk), .rst(rst), .clear_acc(clear_acc),
        .a_in(a1_to_11), .b_in(b1_to_11),
        .a_out(a1_to_end), .b_out(b1_to_end),
        .acc_out(c11)
    );
endmodule
