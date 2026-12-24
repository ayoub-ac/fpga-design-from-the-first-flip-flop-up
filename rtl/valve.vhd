library ieee;
use ieee.std_logic_1164.all;

entity valve is
  generic (FIXED : boolean := false);
  port (level_low, level_high, manual : in std_logic; open_v : out std_logic);
end entity;

architecture rtl of valve is
begin
  bad : if not FIXED generate
    -- [bad
    process (all)
    begin
      if manual = '1' then
        open_v <= '1';
      elsif level_high = '1' then
        open_v <= '0';
      end if;
    end process;
    -- ]bad
  end generate;

  good : if FIXED generate
    -- [good
    process (all)
    begin
      open_v <= '0';
      if manual = '1' then
        open_v <= '1';
      elsif level_high = '0' then
        open_v <= level_low;
      end if;
    end process;
    -- ]good
  end generate;
end architecture;
