library ieee;
use ieee.std_logic_1164.all;

-- A register stage for a stream: every output comes from a flip-flop.
entity skid is
  generic (W : positive := 8);
  port (clk, rst : in  std_logic;
        s_data   : in  std_logic_vector(W - 1 downto 0);
        s_valid  : in  std_logic;
        s_ready  : out std_logic;
        m_data   : out std_logic_vector(W - 1 downto 0) := (others => '0');
        m_valid  : out std_logic := '0';
        m_ready  : in  std_logic);
end entity;

architecture rtl of skid is
  -- [body
  signal spare      : std_logic_vector(W - 1 downto 0) := (others => '0');
  signal spare_full : std_logic := '0';
begin
  s_ready <= not spare_full;

  process (clk)
  begin
    if rising_edge(clk) then
      if m_ready = '1' or m_valid = '0' then      -- the output is free
        if spare_full = '1' then
          m_data <= spare;
        else
          m_data <= s_data;
        end if;
        m_valid    <= spare_full or s_valid;
        spare_full <= '0';
      elsif s_valid = '1' and s_ready = '1' then  -- nowhere to go
        spare      <= s_data;
        spare_full <= '1';
      end if;
      if rst = '1' then
        m_valid    <= '0';
        spare_full <= '0';
      end if;
    end if;
  end process;
  -- ]body
end architecture;
