library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug02 is
  generic (FIXED : boolean := false);
  port (clk : in std_logic; a, b : in unsigned(7 downto 0);
        avg : out unsigned(7 downto 0) := (others => '0'));
end entity;

architecture rtl of bug02 is
begin
  wrong : if not FIXED generate
    -- [bad
    process (clk)
    begin
      if rising_edge(clk) then
        avg <= shift_right(a + b, 1);
      end if;
    end process;
    -- ]bad
  end generate;

  right : if FIXED generate
    -- [good
    process (clk)
    begin
      if rising_edge(clk) then
        avg <= resize(shift_right(resize(a, 9) + b, 1), 8);
      end if;
    end process;
    -- ]good
  end generate;
end architecture;
