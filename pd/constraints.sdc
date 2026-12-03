set ::env(CLOCK_PORT) "clk"
set ::env(CLOCK_PERIOD) "10.0"

create_clock [get_ports clk] -name clk -period 10.0

set_input_delay  2.0 -clock [get_clocks clk] [all_inputs]
set_input_delay  0.0 -clock [get_clocks clk] [get_ports clk]

set_output_delay 2.0 -clock [get_clocks clk] [all_outputs]

set_driving_cell -lib_cell sky130_fd_sc_hd__inv_2 -pin Y [all_inputs]
set_load 0.05 [all_outputs]
