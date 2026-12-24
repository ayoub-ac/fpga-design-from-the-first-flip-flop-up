library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity rotate is
  generic (N_SH : positive := 5);
  port (d  : in  std_logic_vector(2 ** N_SH - 1 downto 0);
        sh : in  unsigned(N_SH - 1 downto 0);
        q  : out std_logic_vector(2 ** N_SH - 1 downto 0));
end entity;

architecture rtl of rotate is
begin
  -- [body
  process (all)
    variable v : std_logic_vector(d'range);
  begin
    v := d;
    for i in sh'range loop
      if sh(i) = '1' then
        v := v rol 2 ** i;
      end if;
    end loop;
    q <= v;
  end process;
  -- ]body
end architecture;
