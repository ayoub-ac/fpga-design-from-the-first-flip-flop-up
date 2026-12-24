library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity swap is
  generic (USE_VAR : boolean := false);
  port (clk, load, swap : in std_logic;
        d1, d2 : in  std_logic_vector(3 downto 0);
        a, b   : out std_logic_vector(3 downto 0));
end entity;

architecture rtl of swap is
begin
  sig : if not USE_VAR generate
    -- [sig
    process (clk)
    begin
      if rising_edge(clk) then
        if load = '1' then
          a <= d1;
          b <= d2;
        elsif swap = '1' then
          a <= b;
          b <= a;
        end if;
      end if;
    end process;
    -- ]sig
  end generate;
  var : if USE_VAR generate
    -- [var
    process (clk)
      variable va, vb : std_logic_vector(3 downto 0);
    begin
      if rising_edge(clk) then
        if load = '1' then
          va := d1;
          vb := d2;
        elsif swap = '1' then
          va := vb;
          vb := va;
        end if;
        a <= va;
        b <= vb;
      end if;
    end process;
    -- ]var
  end generate;
end architecture;
