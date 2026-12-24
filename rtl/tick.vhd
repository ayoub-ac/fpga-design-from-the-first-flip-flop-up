library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity tick is
  generic (PERIOD : positive := 100_000_000);
  port (clk, en : in std_logic; tick : out std_logic := '0');
end entity;

architecture rtl of tick is
  signal cnt : natural range 0 to PERIOD - 1 := 0;
begin
  -- [body
  process (clk)
  begin
    if rising_edge(clk) then
      tick <= '0';
      if en = '1' then
        if cnt = PERIOD - 1 then
          cnt  <= 0;
          tick <= '1';
        else
          cnt <= cnt + 1;
        end if;
      end if;
    end if;
  end process;
  -- ]body
end architecture;
