library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug11 is
  generic (FIXED : boolean := false);
  port (clk    : in  std_logic;
        period : in  unsigned(15 downto 0);        -- of one turn, in us
        rpm    : out unsigned(25 downto 0) := (others => '0'));
end entity;

architecture rtl of bug11 is
  constant US_PER_MINUTE : unsigned(25 downto 0) := to_unsigned(60_000_000, 26);
  signal period_r   : unsigned(15 downto 0) := (others => '1');
  signal busy, done : std_logic := '0';
  signal start      : std_logic;
  signal q          : unsigned(25 downto 0);
begin
  wrong : if not FIXED generate
    -- [bad
    process (clk)
    begin
      if rising_edge(clk) then
        period_r <= period;
        if period_r /= 0 then
          rpm <= US_PER_MINUTE / period_r;
        end if;
      end if;
    end process;
    -- ]bad
  end generate;

  right : if FIXED generate
    -- [good
    start <= not busy and not done;

    u_div : entity work.divider generic map (WA => 26, WB => 16)
      port map (clk => clk, start => start, a => US_PER_MINUTE,
                b => period, busy => busy, done => done, q => q, r => open);

    rpm <= q when rising_edge(clk) and done = '1';
    -- ]good
  end generate;
end architecture;
