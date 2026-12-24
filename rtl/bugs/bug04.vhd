library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug04 is
  generic (FIXED : boolean := false);
  port (clk, rd : in std_logic; addr : in unsigned(3 downto 0);
        data : out unsigned(7 downto 0) := (others => '0');
        valid : out std_logic := '0');
end entity;

architecture rtl of bug04 is
  type rom_t is array (0 to 15) of unsigned(7 downto 0);
  function squares return rom_t is
    variable r : rom_t;
  begin
    for i in r'range loop
      r(i) := to_unsigned(i * i, 8);
    end loop;
    return r;
  end function;
  signal rom : rom_t := squares;
begin
  wrong : if not FIXED generate
    -- [bad
    valid <= rd;
    process (clk)
    begin
      if rising_edge(clk) then
        data <= rom(to_integer(addr));
      end if;
    end process;
    -- ]bad
  end generate;

  right : if FIXED generate
    -- [good
    process (clk)
    begin
      if rising_edge(clk) then
        valid <= rd;
        data  <= rom(to_integer(addr));
      end if;
    end process;
    -- ]good
  end generate;
end architecture;
