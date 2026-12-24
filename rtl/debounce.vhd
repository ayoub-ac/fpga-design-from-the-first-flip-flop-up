library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity debounce is
  generic (N : positive := 1_000_000);
  port (clk, btn : in std_logic; q : out std_logic := '0');
end entity;

architecture rtl of debounce is
  -- [body
  signal sync : std_logic_vector(1 downto 0) := "00";
  signal cnt  : natural range 0 to N - 1 := 0;
begin
  process (clk)
  begin
    if rising_edge(clk) then
      sync <= sync(0) & btn;
      if sync(1) = q then
        cnt <= 0;
      elsif cnt = N - 1 then
        cnt <= 0;
        q   <= sync(1);
      else
        cnt <= cnt + 1;
      end if;
    end if;
  end process;
  -- ]body
end architecture;
