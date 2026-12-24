library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use ieee.math_real.all;

-- Sine generator: a phase that grows and a table.
entity dds is
  generic (PW : positive := 32; AW : positive := 10; DW : positive := 16);
  port (clk  : in  std_logic;
        step : in  unsigned(PW - 1 downto 0);
        sine : out signed(DW - 1 downto 0) := (others => '0'));
end entity;

architecture rtl of dds is
  -- [body
  type rom_t is array (0 to 2 ** AW - 1) of signed(DW - 1 downto 0);

  function make_table return rom_t is
    constant AMP : real := real(2 ** (DW - 1) - 1);
    variable t   : rom_t;
  begin
    for i in t'range loop
      t(i) := to_signed(integer(round(AMP *
                sin(MATH_2_PI * real(i) / real(2 ** AW)))), DW);
    end loop;
    return t;
  end function;

  signal rom   : rom_t := make_table;
  signal phase : unsigned(PW - 1 downto 0) := (others => '0');
begin
  process (clk)
  begin
    if rising_edge(clk) then
      phase <= phase + step;
      sine  <= rom(to_integer(phase(PW - 1 downto PW - AW)));
    end if;
  end process;
  -- ]body
end architecture;
