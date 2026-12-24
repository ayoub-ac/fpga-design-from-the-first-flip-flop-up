create_clock -name clk_a -period 10.000 [get_ports clk_a]
create_clock -name clk_b -period 7.300 [get_ports clk_b]
# [cross
set_max_delay -datapath_only -from [get_cells hold_reg[*]] \
  -to [get_cells data_b_reg[*]] 7.3
set_max_delay -datapath_only -from [get_cells req_a_reg] \
  -to [get_cells u_req/chain_reg[0]] 7.3
set_max_delay -datapath_only -from [get_cells last_b_reg] \
  -to [get_cells u_ack/chain_reg[0]] 10.0
# ]cross
