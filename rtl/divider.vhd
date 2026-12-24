library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Unsigned division, one bit of the quotient per clock cycle.
entity divider is
  generic (WA : positive := 32; WB : positive := 16;
           WRONG : boolean := false);
  port (clk, start : in  std_logic;
        a          : in  unsigned(WA - 1 downto 0);
        b          : in  unsigned(WB - 1 downto 0);
        busy, done : out std_logic := '0';
        q          : out unsigned(WA - 1 downto 0) := (others => '0');
        r          : out unsigned(WB - 1 downto 0) := (others => '0'));
end entity;

architecture rtl of divider is
  signal divisor : unsigned(WB - 1 downto 0) := (others => '0');
  signal steps   : natural range 0 to WA := 0;
begin
  busy <= '1' when steps > 0 else '0';

  good : if not WRONG generate
    -- [body
    process (clk)
      variable part : unsigned(WB downto 0);  -- one bit more than r
    begin
      if rising_edge(clk) then
        done <= '0';
        if steps = 0 then
          if start = '1' then
            divisor <= b;
            q       <= a;
            r       <= (others => '0');
            steps   <= WA;
          end if;
        else
          part := r & q(WA - 1);
          if part >= divisor then
            r <= resize(part - divisor, WB);
            q <= q(WA - 2 downto 0) & '1';
          else
            r <= part(WB - 1 downto 0);
            q <= q(WA - 2 downto 0) & '0';
          end if;
          steps <= steps - 1;
          if steps = 1 then
            done <= '1';
          end if;
        end if;
      end if;
    end process;
    -- ]body
  end generate;

  bad : if WRONG generate
    process (clk)
      variable part : unsigned(WB - 1 downto 0);
    begin
      if rising_edge(clk) then
        done <= '0';
        if steps = 0 then
          if start = '1' then
            divisor <= b;
            q       <= a;
            r       <= (others => '0');
            steps   <= WA;
          end if;
        else
          part := r(WB - 2 downto 0) & q(WA - 1);
          if part >= divisor then
            r <= part - divisor;
            q <= q(WA - 2 downto 0) & '1';
          else
            r <= part;
            q <= q(WA - 2 downto 0) & '0';
          end if;
          steps <= steps - 1;
          if steps = 1 then
            done <= '1';
          end if;
        end if;
      end if;
    end process;
  end generate;
end architecture;
