library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.env.finish;

entity tb_divider is
  generic (WA : positive := 10; WB : positive := 6;
           WRONG : boolean := false);
end entity;

architecture sim of tb_divider is
  signal clk, start, done : std_logic := '0';
  signal a, q             : unsigned(WA - 1 downto 0) := (others => '0');
  signal b, r             : unsigned(WB - 1 downto 0) := (others => '0');
begin
  clk <= not clk after 5 ns;

  dut : entity work.divider
    generic map (WA => WA, WB => WB, WRONG => WRONG)
    port map (clk => clk, start => start, a => a, b => b,
              busy => open, done => done, q => q, r => r);

  process
  begin
    for x in 0 to 2 ** WA - 1 loop
      for y in 1 to 2 ** WB - 1 loop
        a     <= to_unsigned(x, WA);
        b     <= to_unsigned(y, WB);
        start <= '1';
        wait until rising_edge(clk);
        start <= '0';
        wait until rising_edge(clk) and done = '1';
        assert q = x / y and r = x mod y
          report to_string(x) & " / " & to_string(y) & " gives " &
                 to_string(to_integer(q)) & " rest " &
                 to_string(to_integer(r))
          severity failure;
      end loop;
    end loop;
    report "all divisions are correct";
    finish;
  end process;
end architecture;
