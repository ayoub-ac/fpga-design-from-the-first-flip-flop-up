library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Reads len + 1 bytes from a 25LC256 and gives them out one by one.
entity eeprom_read is
  generic (LATE : boolean := true; T_HALF : positive := 10);
  port (clk    : in  std_logic;
        start  : in  std_logic;
        addr   : in  unsigned(14 downto 0);
        len    : in  unsigned(7 downto 0);
        busy   : out std_logic;
        data   : out std_logic_vector(7 downto 0);
        valid  : out std_logic;
        cs_n, sck, mosi : out std_logic;
        miso   : in  std_logic);
end entity;

architecture rtl of eeprom_read is
  -- [body
  type state_t is (IDLE, COMMAND, ADDR_HIGH, ADDR_LOW, READ, FINISH);
  signal state        : state_t := IDLE;
  signal addr_r       : unsigned(14 downto 0) := (others => '0');
  signal left         : unsigned(7 downto 0) := (others => '0');
  signal tx           : std_logic_vector(7 downto 0);
  signal go, ready    : std_logic;
  signal last         : std_logic;
  signal rx_valid     : std_logic;
  signal reading      : std_logic := '0';
begin
  with state select tx <=
    x"03"                                       when COMMAND,
    '0' & std_logic_vector(addr_r(14 downto 8)) when ADDR_HIGH,
    std_logic_vector(addr_r(7 downto 0))        when ADDR_LOW,
    x"00"                                       when others;
  go   <= '0' when state = IDLE or state = FINISH else '1';
  last <= '1' when state = READ and left = 0 else '0';
  busy <= '0' when state = IDLE else '1';

  process (clk)
  begin
    if rising_edge(clk) then
      case state is
        when IDLE =>
          reading <= '0';
          if start = '1' then
            addr_r <= addr;
            left   <= len;
            state  <= COMMAND;
          end if;
        when COMMAND   => if ready then state <= ADDR_HIGH; end if;
        when ADDR_HIGH => if ready then state <= ADDR_LOW;  end if;
        when ADDR_LOW  => if ready then state <= READ;      end if;
        when READ =>
          if ready = '1' then
            reading <= '1';               -- from now on bytes are data
            left    <= left - 1;
            if last = '1' then
              state <= FINISH;
            end if;
          end if;
        when FINISH =>
          if ready = '1' then             -- CS is high again
            state <= IDLE;
          end if;
      end case;
    end if;
  end process;

  valid <= rx_valid and reading;

  u_spi : entity work.spi_byte
    generic map (T_HALF => T_HALF, LATE => LATE)
    port map (clk => clk, tx => tx, last => last, valid => go,
              ready => ready, rx => data, rx_valid => rx_valid,
              cs_n => cs_n, sck => sck, mosi => mosi, miso => miso);
  -- ]body
end architecture;
