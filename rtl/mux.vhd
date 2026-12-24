library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity mux is
  generic (N_SEL : positive := 2);
  port (d   : in  std_logic_vector(2 ** N_SEL - 1 downto 0);
        sel : in  unsigned(N_SEL - 1 downto 0);
        y   : out std_logic);
end entity;

architecture rtl of mux is
begin
  y <= d(to_integer(sel));
end architecture;
