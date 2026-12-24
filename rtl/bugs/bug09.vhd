library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug09 is
  generic (FIXED : boolean := false);
  port (clk_a, clk_b : in std_logic; seen : out std_logic_vector(3 downto 0) := "0000");
end entity;

architecture rtl of bug09 is
  signal cnt  : unsigned(3 downto 0) := (others => '0');
  signal gray : std_logic_vector(3 downto 0) := (others => '0');
  signal wires, s1 : std_logic_vector(3 downto 0) := (others => '0');
begin
  wrong : if not FIXED generate
    -- [bad
    process (clk_a)
    begin
      if rising_edge(clk_a) then
        cnt <= (others => '0') when cnt = 9 else cnt + 1;
      end if;
    end process;
    gray <= std_logic_vector(cnt xor shift_right(cnt, 1))
            when rising_edge(clk_a);
    -- ]bad
  end generate;

  right : if FIXED generate
    -- [good
    process (clk_a)
    begin
      if rising_edge(clk_a) then
        cnt <= (others => '0') when cnt = 15 else cnt + 1;
      end if;
    end process;
    gray <= std_logic_vector(cnt xor shift_right(cnt, 1))
            when rising_edge(clk_a);
    -- ]good
  end generate;
  delay : for i in 0 to 3 generate
    wires(i) <= transport gray(i) after i * 400 ps;
  end generate;
  s1   <= wires when rising_edge(clk_b);
  seen <= s1    when rising_edge(clk_b);
end architecture;
