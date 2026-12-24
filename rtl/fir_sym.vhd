library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use work.fir_pkg.all;

-- 64 taps, one sample per clock cycle, one DSP slice per pair of taps.
entity fir_sym is
  port (clk : in  std_logic;
        x   : in  signed(15 downto 0);
        y   : out signed(15 downto 0) := (others => '0'));
end entity;

architecture rtl of fir_sym is
  -- [body
  constant M : positive := HALF_TAPS;
  type line_t is array (natural range <>) of signed(15 downto 0);
  type pre_t  is array (0 to M - 1) of signed(16 downto 0);
  type mul_t  is array (0 to M - 1) of signed(34 downto 0);
  type acc_t  is array (0 to M - 1) of signed(47 downto 0);
  signal old    : line_t(0 to 2 * M) := (others => (others => '0'));
  signal a1, a2 : line_t(0 to M - 1) := (others => (others => '0'));
  signal ad     : pre_t := (others => (others => '0'));
  signal mr     : mul_t := (others => (others => '0'));
  signal p      : acc_t := (others => (others => '0'));
begin
  process (clk)
  begin
    if rising_edge(clk) then
      old <= x & old(0 to 2 * M - 1);        -- the sample from 63 before
      for k in 0 to M - 1 loop
        if k = 0 then
          a1(k) <= x;
          p(k)  <= resize(mr(k), 48) + HALF;  -- rounding, for free
        else
          a1(k) <= a2(k - 1);                -- two registers per slice
          p(k)  <= p(k - 1) + mr(k);         -- one register per slice
        end if;
        a2(k) <= a1(k);
        ad(k) <= resize(a2(k), 17) + resize(old(2 * M), 17);
        mr(k) <= ad(k) * to_signed(COEFF(k), 18);
      end loop;
      y <= limit(p(M - 1));
    end if;
  end process;
  -- ]body
end architecture;
