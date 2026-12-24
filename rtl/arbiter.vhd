library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Round robin: whoever was served goes to the end of the line.
entity arbiter is
  generic (N : positive := 4; FAIR : boolean := true);
  port (clk   : in  std_logic;
        req   : in  std_logic_vector(N - 1 downto 0);
        grant : out std_logic_vector(N - 1 downto 0) := (others => '0'));
end entity;

architecture rtl of arbiter is
  -- [body
  signal last : natural range 0 to N - 1 := 0;
begin
  process (clk)
    variable k : natural range 0 to N - 1;
  begin
    if rising_edge(clk) then
      grant <= (others => '0');
      for i in N downto 1 loop
        if FAIR then
          k := (last + i) mod N;
        else
          k := i - 1;
        end if;
        if req(k) = '1' then
          grant    <= (others => '0');
          grant(k) <= '1';
          last     <= k;
        end if;
      end loop;
    end if;
  end process;
  -- ]body
end architecture;
