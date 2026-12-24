library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use work.fir_pkg.all;

-- The same filter with one multiplier: one sample every 64 cycles or more.
entity fir_serial is
  port (clk     : in  std_logic;
        x_valid : in  std_logic;
        x       : in  signed(15 downto 0);
        y_valid : out std_logic := '0';
        y       : out signed(15 downto 0) := (others => '0'));
end entity;

architecture rtl of fir_serial is
  constant M : positive := HALF_TAPS;
  type ram_t is array (0 to 2 * M - 1) of signed(15 downto 0);
  type rom_t is array (0 to 2 * M - 1) of signed(17 downto 0);
  function full return rom_t is
    variable r : rom_t;
  begin
    for k in 0 to M - 1 loop
      r(k)             := to_signed(COEFF(k), 18);
      r(2 * M - 1 - k) := to_signed(COEFF(k), 18);
    end loop;
    return r;
  end function;
  signal ram    : ram_t := (others => (others => '0'));
  signal rom    : rom_t := full;
  -- [body
  signal newest, rd : unsigned(5 downto 0) := (others => '0');
  signal tap        : unsigned(5 downto 0) := (others => '0');
  signal run        : std_logic := '0';
  signal first, last : std_logic_vector(1 to 4) := (others => '0');
  signal s          : signed(15 downto 0) := (others => '0');
  signal c          : signed(17 downto 0) := (others => '0');
  signal prod       : signed(33 downto 0) := (others => '0');
  signal acc        : signed(47 downto 0) := (others => '0');
begin
  process (clk)
  begin
    if rising_edge(clk) then
      -- stage 0: addresses
      if x_valid = '1' then
        ram(to_integer(newest + 1)) <= x;
        newest <= newest + 1;
        rd     <= newest + 1;
        tap    <= (others => '0');
        run    <= '1';
      elsif run = '1' then
        rd  <= rd - 1;
        tap <= tap + 1;
        if tap = 63 then
          run <= '0';
        end if;
      end if;
      first <= (run and (nor tap)) & first(1 to 3);
      last  <= (run and (and tap)) & last(1 to 3);
      -- stages 1 to 3: read, multiply, add
      s    <= ram(to_integer(rd));
      c    <= rom(to_integer(tap));
      prod <= s * c;
      if first(2) = '1' then
        acc <= resize(prod, 48) + HALF;
      else
        acc <= acc + prod;
      end if;
      -- stage 4: limit
      y_valid <= last(3);
      if last(3) = '1' then
        y <= limit(acc);
      end if;
    end if;
  end process;
  -- ]body
end architecture;
