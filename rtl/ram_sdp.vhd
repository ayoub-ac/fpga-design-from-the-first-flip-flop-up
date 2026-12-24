library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity ram_sdp is
  generic (AW : positive := 10; DW : positive := 32; OUT_REG : boolean := false);
  port (clk   : in  std_logic;
        we    : in  std_logic;
        waddr : in  unsigned(AW - 1 downto 0);
        wdata : in  std_logic_vector(DW - 1 downto 0);
        raddr : in  unsigned(AW - 1 downto 0);
        rdata : out std_logic_vector(DW - 1 downto 0));
end entity;

architecture rtl of ram_sdp is
  -- [body
  subtype word_t is std_logic_vector(DW - 1 downto 0);
  type ram_t is array (0 to 2 ** AW - 1) of word_t;
  signal ram   : ram_t := (others => (others => '0'));
  signal rd, q : word_t := (others => '0');
begin
  process (clk)
  begin
    if rising_edge(clk) then
      if we = '1' then
        ram(to_integer(waddr)) <= wdata;
      end if;
      rd <= ram(to_integer(raddr));
      q  <= rd;
    end if;
  end process;
  rdata <= q when OUT_REG else rd;
  -- ]body
end architecture;
