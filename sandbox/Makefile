SIM ?= verilator
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES += $(PWD)/mac_pe.v $(PWD)/systolic_2x2.v
TOPLEVEL = systolic_2x2
COCOTB_TEST_MODULES = test_systolic_2x2

EXTRA_ARGS += --trace --trace-structs

include $(shell cocotb-config --makefiles)/Makefile.sim
