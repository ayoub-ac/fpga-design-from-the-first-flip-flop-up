library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- y = x * gain, with gain in Q2.14: rounded and limited to 16 bits.
entity scale is
  port (clk     : in  std_logic;
        x, gain : in  signed(15 downto 0);
        y_floor : out signed(15 downto 0) := (others => '0');
        y       : out signed(15 downto 0) := (others => '0'));
end entity;

architecture rtl of scale is
  -- [body
  constant FRAC : natural := 14;
  constant HALF : signed(31 downto 0) := to_signed(2 ** (FRAC - 1), 32);
  signal p : signed(31 downto 0) := (others => '0');

  function limit(v : signed) return signed is
  begin
    if v > 32767 then
      return to_signed(32767, 16);
    elsif v < -32768 then
      return to_signed(-32768, 16);
    end if;
    return resize(v, 16);
  end function;
begin
  process (clk)
  begin
    if rising_edge(clk) then
      p       <= x * gain;
      y_floor <= limit(shift_right(p, FRAC));
      y       <= limit(shift_right(p + HALF, FRAC));
    end if;
  end process;
  -- ]body
end architecture;
