library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- SPI master, mode 0, for one chip. Times in clock cycles.
entity spi_byte is
  generic (T_HALF : positive := 10;     -- SCK low and high
           T_CSH  : positive := 20;     -- last SCK edge to CS high
           T_CSD  : positive := 10;     -- CS high between two commands
           LATE   : boolean  := true);  -- sample at the falling edge
  port (clk      : in  std_logic;
        tx       : in  std_logic_vector(7 downto 0);
        last     : in  std_logic;
        valid    : in  std_logic;
        ready    : out std_logic;
        rx       : out std_logic_vector(7 downto 0) := (others => '0');
        rx_valid : out std_logic := '0';
        cs_n     : out std_logic := '1';
        sck      : out std_logic := '0';
        mosi     : out std_logic := '0';
        miso     : in  std_logic);
end entity;

architecture rtl of spi_byte is
  -- [body
  type state_t is (IDLE, LOW, HIGH, NEXT_BYTE, HOLD, GAP);
  signal state  : state_t := GAP;
  signal t      : natural range 0 to 255 := 0;
  signal n      : natural range 0 to 7 := 0;
  signal sr     : std_logic_vector(7 downto 0) := (others => '0');
  signal last_r : std_logic := '0';
begin
  ready <= '1' when state = IDLE or state = NEXT_BYTE else '0';
  mosi  <= sr(7);

  process (clk)
  begin
    if rising_edge(clk) then
      rx_valid <= '0';
      t        <= t + 1;
      case state is
        when IDLE | NEXT_BYTE =>
          t <= 0;
          if valid = '1' then
            sr     <= tx;
            last_r <= last;
            cs_n   <= '0';
            state  <= LOW;
          end if;
        when LOW =>
          if t = T_HALF - 1 then
            t   <= 0;
            sck <= '1';
            if not LATE then
              rx <= rx(6 downto 0) & miso;
            end if;
            state <= HIGH;
          end if;
        when HIGH =>
          if t = T_HALF - 1 then
            t   <= 0;
            sck <= '0';
            sr  <= sr(6 downto 0) & '0';
            if LATE then
              rx <= rx(6 downto 0) & miso;
            end if;
            state <= LOW;
            n     <= (n + 1) mod 8;
            if n = 7 then
              rx_valid <= '1';
              state    <= HOLD when last_r = '1' else NEXT_BYTE;
            end if;
          end if;
        when HOLD =>
          if t = T_CSH - 1 then
            t     <= 0;
            cs_n  <= '1';
            state <= GAP;
          end if;
        when GAP =>
          if t = T_CSD - 1 then
            state <= IDLE;
          end if;
      end case;
    end if;
  end process;
  -- ]body
end architecture;
