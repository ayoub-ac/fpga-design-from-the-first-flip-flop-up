library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Sum of eight values and a comparison, with registers after the levels
-- that the mask REGS names: bit 0 after the first additions, and so on.
entity sum8 is
  generic (W : positive := 16; REGS : std_logic_vector(3 downto 0) := "0000");
  port (clk     : in  std_logic;
        valid_i : in  std_logic;
        d       : in  std_logic_vector(8 * W - 1 downto 0);
        limit   : in  unsigned(W + 2 downto 0);
        valid_o : out std_logic := '0';
        over    : out std_logic := '0';
        sum     : out unsigned(W + 2 downto 0) := (others => '0'));
end entity;

architecture rtl of sum8 is
  -- [types
  subtype sum_t is unsigned(W + 2 downto 0);
  type level_t is array (natural range <>) of sum_t;
  signal x                 : level_t(0 to 7) := (others => (others => '0'));
  signal a, a_q            : level_t(0 to 3) := (others => (others => '0'));
  signal b, b_q            : level_t(0 to 1) := (others => (others => '0'));
  signal c, c_q            : sum_t := (others => '0');
  signal limit_r           : sum_t := (others => '0');
  signal v0, v1, v2, v3    : std_logic := '0';
  -- ]types
begin
  -- [logic
  add1 : for i in 0 to 3 generate
    a(i) <= x(2 * i) + x(2 * i + 1);
  end generate;
  add2 : for i in 0 to 1 generate
    b(i) <= a_q(2 * i) + a_q(2 * i + 1);
  end generate;
  c <= b_q(0) + b_q(1);
  -- ]logic

  -- [regs
  r1 : if REGS(0) generate
    a_q <= a when rising_edge(clk);
    v1  <= v0 when rising_edge(clk);
  else generate
    a_q <= a;
    v1  <= v0;
  end generate;
  -- ]regs
  r2 : if REGS(1) generate
    b_q <= b when rising_edge(clk);
    v2  <= v1 when rising_edge(clk);
  else generate
    b_q <= b;
    v2  <= v1;
  end generate;
  r3 : if REGS(2) generate
    c_q <= c when rising_edge(clk);
    v3  <= v2 when rising_edge(clk);
  else generate
    c_q <= c;
    v3  <= v2;
  end generate;

  process (clk)
  begin
    if rising_edge(clk) then
      for i in 0 to 7 loop
        x(i) <= resize(unsigned(d((i + 1) * W - 1 downto i * W)), W + 3);
      end loop;
      limit_r <= limit;
      v0      <= valid_i;
      valid_o <= v3;
      sum     <= c_q;
      over    <= '1' when c_q > limit_r else '0';
    end if;
  end process;
end architecture;
