library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug12 is
  generic (FIXED : boolean := false);
  port (clk, rst : in std_logic; a : in signed(24 downto 0);
        b : in signed(17 downto 0); p : out signed(47 downto 0));
end entity;

architecture rtl of bug12 is
  signal a_r : signed(24 downto 0) := (others => '0');
  signal b_r : signed(17 downto 0) := (others => '0');
  signal m   : signed(42 downto 0) := (others => '0');
  signal p_r : signed(47 downto 0) := (others => '0');
begin
  wrong : if not FIXED generate
    -- [bad
    process (clk, rst)
    begin
      if rst = '1' then
        a_r <= (others => '0');
        b_r <= (others => '0');
        m   <= (others => '0');
        p_r <= (others => '0');
      elsif rising_edge(clk) then
        a_r <= a;
        b_r <= b;
        m   <= a_r * b_r;
        p_r <= p_r + m;
      end if;
    end process;
    -- ]bad
  end generate;

  right : if FIXED generate
    -- [good
    process (clk)
    begin
      if rising_edge(clk) then
        a_r <= a;
        b_r <= b;
        m   <= a_r * b_r;
        p_r <= p_r + m;
        if rst = '1' then
          p_r <= (others => '0');
        end if;
      end if;
    end process;
    -- ]good
  end generate;
  p <= p_r;
end architecture;
