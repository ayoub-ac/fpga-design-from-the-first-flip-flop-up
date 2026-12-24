library ieee;
use ieee.std_logic_1164.all;

entity twins is
  port (a, b, c, d : in std_logic; both, any : out std_logic);
end entity;

architecture rtl of twins is
begin
  -- [body
  both <= a and b and c and d;
  any  <= a or b or c or d;
  -- ]body
end architecture;
