library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug06 is
  generic (FIXED : boolean := false);
  port (clk, have : in std_logic; moved : out std_logic);
end entity;

architecture rtl of bug06 is
  signal valid, ready : std_logic := '0';
begin
  wrong : if not FIXED generate
    -- [bad
    -- sender
    process (clk)
    begin
      if rising_edge(clk) then
        if have = '1' and ready = '1' then
          valid <= '1';
        end if;
        if valid = '1' and ready = '1' then
          valid <= '0';
        end if;
      end if;
    end process;

    -- receiver
    ready <= valid;
    -- ]bad
  end generate;

  right : if FIXED generate
    -- [good
    -- sender
    process (clk)
    begin
      if rising_edge(clk) then
        if valid = '0' or ready = '1' then
          valid <= have;
        end if;
      end if;
    end process;

    -- receiver
    ready <= valid;
    -- ]good
  end generate;
  moved <= valid and ready;
end architecture;
