library ieee;
use ieee.std_logic_1164.all;

entity edge_detect is
  port (clk, d : in std_logic; rise, fall : out std_logic := '0');
end entity;

architecture rtl of edge_detect is
  signal d_1 : std_logic := '0';
begin
  -- [body
  process (clk)
  begin
    if rising_edge(clk) then
      d_1  <= d;
      rise <= d and not d_1;
      fall <= not d and d_1;
    end if;
  end process;
  -- ]body
end architecture;
