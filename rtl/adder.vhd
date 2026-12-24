library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity adder is
  generic (W : positive := 32);
  port (clk  : in  std_logic;
        a, b : in  unsigned(W - 1 downto 0);
        s    : out unsigned(W - 1 downto 0));
end entity;

architecture rtl of adder is
  signal a_r, b_r : unsigned(W - 1 downto 0) := (others => '0');
begin
  process (clk)
  begin
    if rising_edge(clk) then
      a_r <= a;
      b_r <= b;
      s   <= a_r + b_r;
    end if;
  end process;
end architecture;
