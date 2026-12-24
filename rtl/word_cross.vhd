library ieee;
use ieee.std_logic_1164.all;

-- A word crosses while it stands still: request and acknowledge.
entity word_cross is
  generic (W : positive := 16);
  port (clk_a  : in  std_logic;
        data_a : in  std_logic_vector(W - 1 downto 0);
        send_a : in  std_logic;
        busy_a : out std_logic;
        clk_b  : in  std_logic;
        data_b : out std_logic_vector(W - 1 downto 0) := (others => '0');
        new_b  : out std_logic := '0');
end entity;

architecture rtl of word_cross is
  -- [body
  signal hold                 : std_logic_vector(W - 1 downto 0);
  signal req_a, ack_a         : std_logic := '0';
  signal req_b, last_b        : std_logic := '0';
begin
  busy_a <= req_a xor ack_a;

  process (clk_a)
  begin
    if rising_edge(clk_a) then
      if send_a = '1' and busy_a = '0' then
        hold  <= data_a;
        req_a <= not req_a;
      end if;
    end if;
  end process;

  u_req : entity work.sync_bit port map (clk_b, req_a, req_b);
  u_ack : entity work.sync_bit port map (clk_a, last_b, ack_a);

  process (clk_b)
  begin
    if rising_edge(clk_b) then
      last_b <= req_b;
      new_b  <= req_b xor last_b;
      if req_b /= last_b then
        data_b <= hold;
      end if;
    end if;
  end process;
  -- ]body
end architecture;
