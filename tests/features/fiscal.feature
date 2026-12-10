Feature: Government financing, debt, and central-bank liquidity
  Verifies regional government budgets, debt limits, interest arrears,
  reserve loans, central-bank liquidity adjustments, price stability,
  legacy save migration, and the budget API (spec government).

  Scenario: Primary spending scales back under financing limits while accounts reconcile
    Given a new world with government financing enabled
    When global lever "basic_income" is set to 1.5
    And the debt limit is lowered to 2% of annual GDP
    And the simulation runs for 24 weeks
    Then every week borrowing stays within available credit
    And every week debt, reserve loans, interest arrears, and treasury cash reconcile with weekly flows
    And every week government revenue equals total tax receipts plus reserve interest
    And every week treasury cash stays nonnegative
    And every week actual basic income does not exceed requested basic income
    And every week primary spending is scaled down due to funding limits
    And the government borrows during the run
    And money is conserved on every tick
    And the requested "basic_income" lever setting stays at 1.5

  Scenario: Settlement waterfall accrues bond interest arrears under cash shortfall and clears them once funds return
    Given a new world with government financing enabled
    And annual GDP falls to 1% of its starting level with bonds equal to GDP and owners owing 100 in reserve loans to the treasury
    Then no new credit is available even when owners hold 5000 in cash
    When owners and the treasury both have 0 cash and 1 in bond interest is due to owners
    Then unpaid bond interest accrues as 1 in arrears
    And owners' reserve loans remain at 100 with 0 principal repaid
    And net money (circulating money minus central bank issuance) is unchanged by settlement
    When owners hold 1 in cash and another 1 in bond interest is due to owners
    Then owners' reserve loan repayments into the treasury fund the bond interest paid
    And no bond principal is repaid
    And net money (circulating money minus central bank issuance) is unchanged by settlement
    When the treasury holds 3 in cash and another 1 in bond interest is due to owners
    Then all bond interest arrears are cleared
    And all outstanding bond interest is paid to owners
    And owners also repay reserve loan principal to the treasury
    And net money (circulating money minus central bank issuance) is unchanged by settlement

  Scenario: Weekly settlement injects central bank liquidity during deflation while conserving net money
    Given a new world with government financing enabled
    When prices fall to 50% of baseline and weekly fiscal settlement runs
    Then the central bank issues positive liquidity into owner cash
    And central bank money matches net issuance
    And owner cash reflects issuance and reserve loan flows
    And net money (circulating money minus central bank issuance) matches the starting baseline

  Scenario: Weekly settlement withdraws central bank liquidity during inflation without breaching the owner buffer
    Given a new world with government financing enabled
    When prices rise to 200% of baseline with owner cash 1 above the liquidity buffer
    And weekly fiscal settlement runs
    Then the central bank withdraws liquidity
    And owner cash stays at or above the liquidity buffer
    And net money (circulating money minus central bank issuance) is unchanged by settlement

  Scenario: Multi-week simulation stabilizes a deflation shock via central bank liquidity
    Given a new world with government financing enabled
    When prices are shocked to 60% of baseline
    And the simulation runs for 26 weeks
    Then cumulative central bank liquidity issuance is positive
    And world CPI moves back toward 1.0 without overshooting
    And money is conserved on every tick

  Scenario: Multi-week simulation stabilizes an inflation shock via central bank tightening
    Given a new world with government financing enabled
    When prices are shocked to 180% of baseline
    And the simulation runs for 26 weeks
    Then cumulative central bank liquidity issuance is negative
    And world CPI moves back toward 1.0 without undershooting
    And money is conserved on every tick

  Scenario: Default 2050 baseline keeps consumer prices within the stability band
    Given the default 2026 to 2050 baseline simulation
    Then final world CPI stays between 0.5 and 3.0

  Scenario: Budget API aggregates regional budgets and keeps spending levers independent of taxes
    Given a new world with government financing enabled
    When global lever "automation_tax" for "robots" is set to 0.5 and the simulation advances 1 week
    Then requested spending levers are unchanged
    And the budget API reports active financing and itemized flows for the world
    And the budget API returns 404 for an unknown region
    And world budget totals equal the sum of all regional budgets
    And world debt-to-GDP equals world government debt divided by world annual GDP

  Scenario: Legacy saves without government financing migrate cleanly and resume identically
    Given a legacy save from before government financing with -10 and 5 in regional government cash
    When the legacy save is loaded
    Then negative government cash becomes 10 in legacy debt and positive cash stays 5 in the treasury
    And total money is preserved across migration
    And itemized government tax history starts empty
    When the migrated world runs for 12 weeks and is saved and reloaded
    Then government financing remains active
    And stepping both worlds produces identical history
