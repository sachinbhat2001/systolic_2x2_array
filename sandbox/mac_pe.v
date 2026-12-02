module mac_pe #(
    parameter DATA_W = 8,
    parameter ACC_W  = 20
) (
    input  wire                     clk,
    input  wire                     rst,
    input  wire                     clear_acc,
    input  wire signed [DATA_W-1:0] a_in,
    input  wire signed [DATA_W-1:0] b_in,
    output reg  signed [DATA_W-1:0] a_out,
    output reg  signed [DATA_W-1:0] b_out,
    output reg  signed [ACC_W-1:0]  acc_out
);
    wire signed [2*DATA_W-1:0] prod     = a_in * b_in;
    wire signed [ACC_W-1:0]  prod_ext = {{(ACC_W - 2*DATA_W){prod[2*DATA_W-1]}}, prod};

    always @(posedge clk) begin
        if (rst) begin
            a_out   <= '0;
            b_out   <= '0;
            acc_out <= '0;
        end else begin
            a_out <= a_in;
            b_out <= b_in;
            if (clear_acc) begin
                acc_out <= prod_ext;
            end else begin
                acc_out <= acc_out + prod_ext;
            end
        end
    end
endmodule
