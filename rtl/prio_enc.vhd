library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity prio_enc is
  generic (N_OUT : positive := 3);
  port (req   : in  std_logic_vector(2 ** N_OUT - 1 downto 0);
        index : out unsigned(N_OUT - 1 downto 0);
        found : out std_logic);
end entity;

architecture rtl of prio_enc is
begin
  -- [body
  process (all)
  begin
    index <= (others => '0');
    found <= '0';
    for i in req'range loop
      if req(i) = '1' then
        index <= to_unsigned(i, N_OUT);
        found <= '1';
      end if;
    end loop;
  end process;
  -- ]body
end architecture;
