library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity sat_add is
  generic (W : positive := 8);
  port (clk  : in  std_logic;
        a, b : in  signed(W - 1 downto 0);
        wrap : out signed(W - 1 downto 0) := (others => '0');
        sat  : out signed(W - 1 downto 0) := (others => '0'));
end entity;

architecture rtl of sat_add is
  -- [body
  subtype num_t is signed(W - 1 downto 0);
  constant LARGEST  : num_t := to_signed(2 ** (W - 1) - 1, W);
  constant SMALLEST : num_t := to_signed(-2 ** (W - 1), W);
begin
  process (clk)
    variable sum : signed(W downto 0);
  begin
    if rising_edge(clk) then
      sum := resize(a, W + 1) + resize(b, W + 1);
      wrap <= sum(W - 1 downto 0);
      if sum(W) = sum(W - 1) then
        sat <= sum(W - 1 downto 0);
      elsif sum(W) = '0' then
        sat <= LARGEST;
      else
        sat <= SMALLEST;
      end if;
    end if;
  end process;
  -- ]body
end architecture;
