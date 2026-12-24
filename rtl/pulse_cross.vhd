library ieee;
use ieee.std_logic_1164.all;

-- One pulse in clock domain A becomes one pulse in domain B.
entity pulse_cross is
  port (clk_a, pulse_a : in std_logic; clk_b : in std_logic; pulse_b : out std_logic := '0');
end entity;

architecture rtl of pulse_cross is
  -- [body
  signal toggle_a, toggle_b, last_b : std_logic := '0';
begin
  toggle_a <= toggle_a xor pulse_a when rising_edge(clk_a);

  u_sync : entity work.sync_bit port map (clk_b, toggle_a, toggle_b);

  last_b  <= toggle_b            when rising_edge(clk_b);
  pulse_b <= toggle_b xor last_b when rising_edge(clk_b);
  -- ]body
end architecture;
