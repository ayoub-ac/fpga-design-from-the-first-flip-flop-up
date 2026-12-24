library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Sends 24-bit colors to a chain of LEDs with one wire.
entity led_chain is
  generic (CLK_MHZ : positive := 100);
  port (clk   : in  std_logic;
        color : in  std_logic_vector(23 downto 0);   -- G, R, B
        valid : in  std_logic;
        ready : out std_logic;
        dout  : out std_logic := '0');
end entity;

architecture rtl of led_chain is
  -- [const
  constant T0H  : positive := CLK_MHZ * 300 / 1000;   -- 0.30 us
  constant T1H  : positive := CLK_MHZ * 650 / 1000;   -- 0.65 us
  constant TBIT : positive := CLK_MHZ * 1250 / 1000;  -- 1.25 us
  constant TRES : positive := CLK_MHZ * 300;          -- 300 us
  -- ]const
  -- [body
  type state_t is (IDLE, HIGH, LOW, LATCH);
  signal state : state_t := LATCH;
  signal t     : natural range 0 to TRES := 0;
  signal bits  : natural range 0 to 23 := 0;
  signal sr    : std_logic_vector(23 downto 0) := (others => '0');
begin
  ready <= '1' when state = IDLE
           or (state = LOW and t = TBIT - 1 and bits = 23) else '0';

  process (clk)
  begin
    if rising_edge(clk) then
      t <= t + 1;
      case state is
        when IDLE =>
          t <= 0;
          if valid = '1' then
            sr    <= color;
            bits  <= 0;
            dout  <= '1';
            state <= HIGH;
          end if;
        when HIGH =>
          if (t = T0H - 1 and sr(23) = '0') or t = T1H - 1 then
            dout  <= '0';
            state <= LOW;
          end if;
        when LOW =>
          if t = TBIT - 1 then
            t  <= 0;
            sr <= sr(22 downto 0) & '0';
            if bits /= 23 then
              bits  <= bits + 1;
              dout  <= '1';
              state <= HIGH;
            elsif valid = '1' then
              sr    <= color;
              bits  <= 0;
              dout  <= '1';
              state <= HIGH;
            else
              state <= LATCH;
            end if;
          end if;
        when LATCH =>
          if t = TRES - 1 then
            t     <= 0;
            state <= IDLE;
          end if;
      end case;
    end if;
  end process;
  -- ]body
end architecture;
