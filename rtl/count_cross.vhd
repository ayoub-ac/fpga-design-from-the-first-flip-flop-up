library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- A counter seen from another clock domain, in binary or in Gray code.
-- SKEW_PS is the difference of the wire delays, for the simulation only.
entity count_cross is
  generic (W : positive := 4; GRAY : boolean := false; SKEW_PS : natural := 0);
  port (clk_a, clk_b : in  std_logic;
        cnt_a        : out unsigned(W - 1 downto 0);
        cnt_b        : out unsigned(W - 1 downto 0));
end entity;

architecture rtl of count_cross is
  -- [gray
  function to_gray(b : unsigned) return std_logic_vector is
  begin
    return std_logic_vector(b xor shift_right(b, 1));
  end function;

  function from_gray(g : std_logic_vector) return unsigned is
    variable b : unsigned(g'length - 1 downto 0) := unsigned(g);
  begin
    for i in b'high - 1 downto 0 loop
      b(i) := b(i + 1) xor b(i);
    end loop;
    return b;
  end function;
  -- ]gray
  signal cnt         : unsigned(W - 1 downto 0) := (others => '0');
  signal code, wires : std_logic_vector(W - 1 downto 0) := (others => '0');
  signal s1, s2      : std_logic_vector(W - 1 downto 0) := (others => '0');
begin
  process (clk_a)
    variable nxt : unsigned(W - 1 downto 0);
  begin
    if rising_edge(clk_a) then
      nxt  := cnt + 1;
      cnt  <= nxt;
      code <= to_gray(nxt) when GRAY else std_logic_vector(nxt);
    end if;
  end process;

  delay : for i in code'range generate
    wires(i) <= transport code(i) after i * SKEW_PS * 1 ps;
  end generate;

  s1 <= wires when rising_edge(clk_b);
  s2 <= s1    when rising_edge(clk_b);
  cnt_a <= cnt;
  cnt_b <= from_gray(s2) when GRAY else unsigned(s2);
end architecture;
