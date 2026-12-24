library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug03 is
  generic (FIXED : boolean := false);
  port (clk : in std_logic;
        temp, limit : in std_logic_vector(7 downto 0);
        alarm : out std_logic := '0');
end entity;

architecture rtl of bug03 is
begin
  wrong : if not FIXED generate
    -- [bad
    process (clk)
    begin
      if rising_edge(clk) then
        alarm <= '0';
        if unsigned(temp) > unsigned(limit) then   -- too hot
          alarm <= '1';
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
        alarm <= '0';
        if signed(temp) > signed(limit) then       -- too hot
          alarm <= '1';
        end if;
      end if;
    end process;
    -- ]good
  end generate;
end architecture;
