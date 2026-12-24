library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity alu is
  generic (W : positive := 16);
  port (a, b : in  unsigned(W - 1 downto 0);
        op   : in  std_logic_vector(2 downto 0);
        y    : out unsigned(W - 1 downto 0);
        zero : out std_logic);
end entity;

architecture rtl of alu is
begin
  -- [body
  process (all)
  begin
    case op is
      when "000"  => y <= a + b;
      when "001"  => y <= a - b;
      when "010"  => y <= a and b;
      when "011"  => y <= a or b;
      when "100"  => y <= a xor b;
      when "101"  => y <= shift_left(a, 1);
      when "110"  => y <= shift_right(a, 1);
      when others => y <= b;
    end case;
  end process;

  zero <= '1' when y = 0 else '0';
  -- ]body
end architecture;
