library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Written by tools/fir_design.py: 64 taps, pass 10 MHz, stop 16 MHz
package fir_pkg is
  constant HALF_TAPS : positive := 32;
  type coeff_t is array (0 to HALF_TAPS - 1) of integer;
  constant COEFF : coeff_t := (   -- Q1.17, the other half is symmetric
        12,     -8,    -48,    -77,    -50,     50,
       177,    226,    105,   -175,   -453,   -493,
      -150,    463,    965,    911,    127,  -1048,
     -1850,  -1525,     79,   2198,   3412,   2469,
      -747,  -4734,  -6822,  -4469,   3218,  14625,
     26020,  33127);
  constant HALF : positive := 2 ** 16;      -- one half of the last bit
  function limit(p : signed(47 downto 0)) return signed;
end package;

package body fir_pkg is
  -- [limit
  -- cuts 17 bits and limits; the half has been added before
  function limit(p : signed(47 downto 0)) return signed is
    constant ZEROS : signed(47 downto 32) := (others => '0');
  begin
    if p(47 downto 32) = ZEROS or p(47 downto 32) = not ZEROS then
      return p(32 downto 17);               -- all copies of the sign
    elsif p(47) = '0' then
      return to_signed(32767, 16);
    end if;
    return to_signed(-32768, 16);
  end function;
  -- ]limit
end package body;
