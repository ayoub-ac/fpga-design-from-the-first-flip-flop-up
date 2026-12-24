library ieee;
use ieee.std_logic_1164.all;

entity parity6 is
  port (d : in std_logic_vector(5 downto 0); y : out std_logic);
end entity;

architecture rtl of parity6 is
begin
  y <= xor d;
end architecture;
