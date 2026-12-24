library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity mult_acc is
  generic (AW : positive := 25; BW : positive := 18; PW : positive := 48);
  port (clk, clr : in  std_logic;
        a        : in  signed(AW - 1 downto 0);
        b        : in  signed(BW - 1 downto 0);
        p        : out signed(PW - 1 downto 0));
end entity;

architecture rtl of mult_acc is
  signal a_r : signed(AW - 1 downto 0) := (others => '0');
  signal b_r : signed(BW - 1 downto 0) := (others => '0');
  signal m   : signed(AW + BW - 1 downto 0) := (others => '0');
  signal acc : signed(PW - 1 downto 0) := (others => '0');
  signal clr_1, clr_2 : std_logic := '0';
begin
  -- [body
  process (clk)
  begin
    if rising_edge(clk) then
      a_r   <= a;
      b_r   <= b;
      clr_1 <= clr;
      m     <= a_r * b_r;
      clr_2 <= clr_1;
      if clr_2 = '1' then
        acc <= resize(m, PW);
      else
        acc <= acc + m;
      end if;
    end if;
  end process;
  p <= acc;
  -- ]body
end architecture;
