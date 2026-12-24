library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- One pulse for a short press, another for a long one.
entity press is
  generic (T_LONG : positive := 800);        -- in ticks
  port (clk, tick, btn : in std_logic;       -- btn: synchronized, debounced
        short, long    : out std_logic := '0');
end entity;

architecture rtl of press is
  -- [body
  type state_t is (IDLE, PRESSED, HELD);
  signal state : state_t := IDLE;
  signal timer : natural range 0 to T_LONG - 1 := 0;
begin
  process (clk)
  begin
    if rising_edge(clk) then
      short <= '0';
      long  <= '0';
      case state is
        when IDLE =>
          timer <= 0;
          if btn = '1' then
            state <= PRESSED;
          end if;
        when PRESSED =>
          if btn = '0' then
            short <= '1';
            state <= IDLE;
          elsif tick = '1' then
            if timer = T_LONG - 1 then
              long  <= '1';
              state <= HELD;
            else
              timer <= timer + 1;
            end if;
          end if;
        when HELD =>
          if btn = '0' then
            state <= IDLE;
          end if;
      end case;
    end if;
  end process;
  -- ]body
end architecture;
