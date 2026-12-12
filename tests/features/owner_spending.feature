Feature: Owner spending, saving and giving
  Owners' spending grows with their real income per owner to the power eta (0.7), cash never
  funds their consumption, and they give a share of their surplus as basic income in their
  region (spec owner-spending).

  Scenario: Owners' spending grows more slowly than their income
    Given the 2026 to 2050 baseline simulation
    Then owners' spending is finite and never negative in any region
    And in North America owners' income grows more than twice as fast as their spending by 2050

  Scenario: Owners give a share of their surplus, paid to workers like basic income
    Given a new world starting in 2026
    When the world runs for 8 weeks
    Then every week philanthropy is 10% of owners' surplus in every region
    And money is conserved

  Scenario: Start-of-game scenarios change owners' behaviour and nothing else
    Given the game configuration
    Then the scenario "owners_hoard" sets eta 0 and giving 0
    And the scenario "insatiable_owners" sets eta 1 and keeps giving at 0.1
    And the scenario "benevolent_owners" keeps eta at 0.7 and sets giving 1
    And an unknown scenario is refused

  Scenario: Benevolent owners give away all of their surplus
    Given a world with the scenario "benevolent_owners"
    When the world runs for 8 weeks
    Then every week philanthropy is 100% of owners' surplus in every region
    And money is conserved
