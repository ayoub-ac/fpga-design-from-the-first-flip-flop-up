library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug01 is
  generic (FIXED : boolean := false);
  port (clk : in std_logic; tick : out std_logic := '0');
end entity;

architecture rtl of bug01 is
  signal cnt : unsigned(3 downto 0) := (others => '0');
begin
  wrong : if not FIXED generate
    -- [bad
    process (clk)
    begin
      if rising_edge(clk) then
        tick <= '0';
        if cnt = 10 then
          cnt  <= (others => '0');
          tick <= '1';
        else
          cnt <= cnt + 1;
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
        tick <= '0';
        if cnt = 10 - 1 then
          cnt  <= (others => '0');
          tick <= '1';
        else
          cnt <= cnt + 1;
        end if;
      end if;
    end process;
    -- ]good
  end generate;
end architecture;
