library ieee;
use ieee.std_logic_1164.all;
library unisim;
use unisim.vcomponents.all;

-- 100 MHz from the board: 200 MHz and 50 MHz for the design.
entity clock_gen is
  port (clk100           : in  std_logic;
        clk200, clk50    : out std_logic;
        locked           : out std_logic);
end entity;

architecture rtl of clock_gen is
  signal fb, c200, c50 : std_logic;
begin
  -- [body
  u_mmcm : MMCME2_BASE
    generic map (
      CLKIN1_PERIOD    => 10.0,   -- ns, 100 MHz
      DIVCLK_DIVIDE    => 1,      -- D
      CLKFBOUT_MULT_F  => 10.0,   -- M: the VCO runs at 1000 MHz
      CLKOUT0_DIVIDE_F => 5.0,    -- 200 MHz
      CLKOUT1_DIVIDE   => 20)     -- 50 MHz
    port map (
      CLKIN1   => clk100, CLKFBIN => fb, CLKFBOUT => fb,
      CLKOUT0  => c200,   CLKOUT1 => c50,
      LOCKED   => locked, PWRDWN  => '0', RST => '0');

  u_buf200 : BUFG port map (I => c200, O => clk200);
  u_buf50  : BUFG port map (I => c50,  O => clk50);
  -- ]body
end architecture;
