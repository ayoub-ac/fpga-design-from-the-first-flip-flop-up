library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity compare is
  generic (W : positive := 32; KIND : string := "eq");
  port (clk  : in  std_logic;
        a, b : in  unsigned(W - 1 downto 0);
        y    : out std_logic := '0');
end entity;

architecture rtl of compare is
  signal a_r, b_r : unsigned(W - 1 downto 0) := (others => '0');
  constant LIMIT  : unsigned(W - 1 downto 0) := to_unsigned(49_999_999, W);
begin
  process (clk)
    variable yes : boolean;
  begin
    if rising_edge(clk) then
      a_r <= a;
      b_r <= b;
      if KIND = "eq" then
        yes := a_r = b_r;
      elsif KIND = "lt" then
        yes := a_r < b_r;
      else
        yes := a_r = LIMIT;
      end if;
      if yes then
        y <= '1';
      else
        y <= '0';
      end if;
    end if;
  end process;
end architecture;
