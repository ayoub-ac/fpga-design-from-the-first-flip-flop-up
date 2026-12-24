library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Counts events between start and stop; stops by itself at a limit.
entity event_meter is
  port (clk, start, stop, event : in std_logic;
        limit_we : in  std_logic;
        limit    : in  unsigned(31 downto 0);
        result   : out unsigned(31 downto 0) := (others => '0');
        done     : out std_logic := '0');
end entity;

architecture rtl of event_meter is
  type state_t is (IDLE, CLEAR, COUNT, STORE, REPORT_DONE);
  signal state   : state_t := IDLE;
  signal cnt     : unsigned(31 downto 0) := (others => '0');
  signal limit_r : unsigned(31 downto 0) := (others => '1');
begin
  process (clk)
  begin
    if rising_edge(clk) then
      done <= '0';
      if limit_we = '1' then
        limit_r <= limit;
      end if;
      case state is
        when IDLE =>
          if start = '1' then
            state <= CLEAR;
          end if;
        when CLEAR =>
          cnt   <= (others => '0');
          state <= COUNT;
        when COUNT =>
          if event = '1' then
            cnt <= cnt + 1;
          end if;
          if stop = '1' or cnt >= limit_r then
            state <= STORE;
          end if;
        when STORE =>
          result <= cnt;
          state  <= REPORT_DONE;
        when REPORT_DONE =>
          done  <= '1';
          state <= IDLE;
      end case;
    end if;
  end process;
end architecture;
