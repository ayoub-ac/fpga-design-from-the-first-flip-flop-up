library ieee;
use ieee.std_logic_1164.all;

entity delay_line is
  generic (N : positive := 32; WITH_RESET : boolean := false);
  port (clk, rst, d : in std_logic; q : out std_logic);
end entity;

architecture rtl of delay_line is
  signal line_r : std_logic_vector(N - 1 downto 0) := (others => '0');
begin
  -- [body
  process (clk)
  begin
    if rising_edge(clk) then
      line_r <= line_r(N - 2 downto 0) & d;
      if WITH_RESET and rst = '1' then
        line_r <= (others => '0');
      end if;
    end if;
  end process;
  q <= line_r(N - 1);
  -- ]body
end architecture;
