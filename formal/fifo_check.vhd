library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- The FIFO beside the simplest possible queue: both get the same words.
entity fifo_check is
  port (clk, rst, wr_valid, rd_ready : in std_logic;
        wr_data : in std_logic_vector(1 downto 0));
end entity;

architecture formal of fifo_check is
  type queue_t is array (0 to 4) of std_logic_vector(1 downto 0);
  signal queue              : queue_t := (others => "00");
  signal n                  : natural range 0 to 7 := 0;
  signal wr_ready, rd_valid : std_logic;
  signal rd_data            : std_logic_vector(1 downto 0);
  signal count              : unsigned(2 downto 0);
begin
  dut : entity work.fifo generic map (AW => 2, DW => 2)
    port map (clk, rst, wr_valid, wr_data, wr_ready, rd_valid, rd_data,
              rd_ready, count);

  process (clk)
    variable k : natural range 0 to 7;
  begin
    if rising_edge(clk) then
      k := n;
      if rd_valid = '1' and rd_ready = '1' then
        queue(0 to 3) <= queue(1 to 4);
        k := k - 1;
      end if;
      if wr_valid = '1' and wr_ready = '1' then
        queue(k) <= wr_data;
        k := k + 1;
      end if;
      n <= k;
      if rst = '1' then
        n <= 0;
      end if;
    end if;
  end process;

  -- [rules
  default clock is rising_edge(clk);
  assert always count <= 4;
  assert always n = to_integer(count);
  assert always rd_valid = '1' -> (n > 0 and rd_data = queue(0));
  assert always {n > 0 and rst = '0' and rd_ready = '0'} |=> rd_valid = '1';
  -- ]rules
end architecture;
