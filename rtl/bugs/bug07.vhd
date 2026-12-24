library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug07 is
  generic (FIXED : boolean := false);
  port (clk, start, done_a, done_b : in std_logic;
        go_a, go_b : out std_logic := '0'; busy : out std_logic);
end entity;

architecture rtl of bug07 is
  type state_t is (IDLE, WAIT_A, WAIT_B);
  signal state          : state_t := IDLE;
  signal seen_a, seen_b : std_logic := '0';
begin
  wrong : if not FIXED generate
    -- [bad
    process (clk)
    begin
      if rising_edge(clk) then
        go_a <= '0';
        go_b <= '0';
        case state is
          when IDLE =>
            if start = '1' then
              go_a  <= '1';
              go_b  <= '1';
              state <= WAIT_A;
            end if;
          when WAIT_A =>
            if done_a = '1' then
              state <= WAIT_B;
            end if;
          when WAIT_B =>
            if done_b = '1' then
              state <= IDLE;
            end if;
        end case;
      end if;
    end process;
    -- ]bad
  end generate;

  right : if FIXED generate
    -- [good
    process (clk)
    begin
      if rising_edge(clk) then
        go_a <= '0';
        go_b <= '0';
        seen_a <= seen_a or done_a;
        seen_b <= seen_b or done_b;
        case state is
          when IDLE =>
            seen_a <= '0';
            seen_b <= '0';
            if start = '1' then
              go_a  <= '1';
              go_b  <= '1';
              state <= WAIT_A;
            end if;
          when others =>
            if seen_a = '1' and seen_b = '1' then
              state <= IDLE;
            end if;
        end case;
      end if;
    end process;
    -- ]good
  end generate;
  busy <= '0' when state = IDLE else '1';
end architecture;
