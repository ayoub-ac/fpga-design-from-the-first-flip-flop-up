library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bug08 is
  generic (FIXED : boolean := false);
  port (clk, button : in std_logic; state : out std_logic_vector(3 downto 0) := "0001");
end entity;

architecture rtl of bug08 is
  signal button_1, button_2 : std_logic := '0';   -- the same signal, two wires
  signal sync : std_logic_vector(1 downto 0) := "00";
begin
  wrong : if not FIXED generate
    -- [bad
    -- state is one-hot: "0001", "0010", "0100", "1000"
    process (clk)
    begin
      if rising_edge(clk) then
        if button_1 = '1' then
          state(1 downto 0) <= state(0) & state(3);
        end if;
        if button_2 = '1' then
          state(3 downto 2) <= state(2 downto 1);
        end if;
      end if;
    end process;
    -- ]bad
  end generate;

  right : if FIXED generate
    -- [good
    sync <= sync(0) & button when rising_edge(clk);

    process (clk)
    begin
      if rising_edge(clk) then
        if sync(1) = '1' then
          state <= state(2 downto 0) & state(3);
        end if;
      end if;
    end process;
    -- ]good
  end generate;
  button_1 <= transport button after 0.4 ns;
  button_2 <= transport button after 1.9 ns;
end architecture;
