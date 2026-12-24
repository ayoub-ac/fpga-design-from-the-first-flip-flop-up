library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity pwm is
  generic (W : positive := 8);
  port (clk  : in  std_logic;
        duty : in  unsigned(W downto 0);
        q    : out std_logic := '0');
end entity;

architecture rtl of pwm is
  signal cnt    : unsigned(W - 1 downto 0) := (others => '0');
  signal duty_r : unsigned(W downto 0) := (others => '0');
begin
  -- [body
  process (clk)
  begin
    if rising_edge(clk) then
      cnt <= cnt + 1;
      if cnt = 2 ** W - 1 then
        duty_r <= duty;
      end if;
      if cnt < duty_r then
        q <= '1';
      else
        q <= '0';
      end if;
    end if;
  end process;
  -- ]body
end architecture;
