library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- The register stage between a well-behaved sender and any receiver.
entity skid_check is
  port (clk, rst, s_valid, m_ready : in std_logic;
        s_data : in std_logic_vector(1 downto 0));
end entity;

architecture formal of skid_check is
  signal s_ready, m_valid : std_logic;
  signal m_data           : std_logic_vector(1 downto 0);
  signal q0, q1           : std_logic_vector(1 downto 0) := "00";
  signal n                : natural range 0 to 3 := 0;
begin
  dut : entity work.skid generic map (W => 2)
    port map (clk, rst, s_data, s_valid, s_ready, m_data, m_valid, m_ready);

  -- the words that are inside, the oldest in q0
  process (clk)
    variable k : natural range 0 to 3;
  begin
    if rising_edge(clk) then
      k := n;
      if m_valid = '1' and m_ready = '1' then
        q0 <= q1;
        k  := k - 1;
      end if;
      if s_valid = '1' and s_ready = '1' then
        if k = 0 then
          q0 <= s_data;
        else
          q1 <= s_data;
        end if;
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

  -- what the sender promises
  assume always {s_valid = '1' and s_ready = '0' and rst = '0'} |=>
    s_valid = '1' and s_data = prev(s_data);

  -- what the stage must do
  assert always {m_valid = '1' and m_ready = '0' and rst = '0'} |=>
    m_valid = '1' and m_data = prev(m_data);
  assert always m_valid = '1' -> (n > 0 and m_data = q0);
  assert always n <= 2;
  assert always n = 0 -> s_ready = '1';
  -- ]rules
end architecture;
