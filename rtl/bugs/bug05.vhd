library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug05 is
  generic (FIXED : boolean := false);
  port (clk, valid, ready : in std_logic; words : out unsigned(7 downto 0) := (others => '0'));
end entity;

architecture rtl of bug05 is
begin
  wrong : if not FIXED generate
    -- [bad
    process (clk)
    begin
      if rising_edge(clk) then
        if valid = '1' then
          words <= words + 1;
        end if;
      end if;
    end process;
    -- ]bad
  end generate;

  right : if FIXED generate
    -- [good
    process (clk)
    begin
      if rising_edge(clk) then
        if valid = '1' and ready = '1' then
          words <= words + 1;
        end if;
      end if;
    end process;
    -- ]good
  end generate;
end architecture;
