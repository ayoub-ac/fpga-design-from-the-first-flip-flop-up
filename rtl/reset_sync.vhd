library ieee;
use ieee.std_logic_1164.all;

-- Reset goes on at once and off with the clock.
entity reset_sync is
  generic (N : positive := 3);
  port (clk, rst_async : in std_logic; rst : out std_logic);
end entity;

architecture rtl of reset_sync is
  -- [body
  signal chain : std_logic_vector(N - 1 downto 0) := (others => '1');
  attribute async_reg : string;
  attribute async_reg of chain : signal is "true";
begin
  process (clk, rst_async)
  begin
    if rst_async = '1' then
      chain <= (others => '1');
    elsif rising_edge(clk) then
      chain <= chain(N - 2 downto 0) & '0';
    end if;
  end process;
  rst <= chain(N - 1);
  -- ]body
end architecture;
