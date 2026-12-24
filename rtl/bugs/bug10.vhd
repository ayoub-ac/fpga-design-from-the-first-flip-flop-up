library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug10 is
  generic (FIXED : boolean := false);
  port (clk, first : in std_logic; a, b : in signed(7 downto 0);
        acc : out signed(19 downto 0) := (others => '0'));
end entity;

architecture rtl of bug10 is
  signal prod    : signed(15 downto 0) := (others => '0');
  signal first_1 : std_logic := '0';
begin
  wrong : if not FIXED generate
    -- [bad
    process (clk)
    begin
      if rising_edge(clk) then
        prod <= a * b;
        if first = '1' then
          acc <= resize(prod, 20);
        else
          acc <= acc + prod;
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
        first_1 <= first;
        prod <= a * b;
        if first_1 = '1' then
          acc <= resize(prod, 20);
        else
          acc <= acc + prod;
        end if;
      end if;
    end process;
    -- ]good
  end generate;
end architecture;
