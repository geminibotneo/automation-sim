Feature: Population transitions and conservation
  Populations (humans and agents) change only through explicit transitions:
  adding new members (births or spinning up agents), removing members (deaths
  or spinning down agents), moving members between cohorts within a group
  (aging), and transferring members between groups (retraining, vocation
  changes, or migration). Population counts can never go negative.

  Scenario: Adding members increases a group's population by the exact amount added
    Given a population group with 100 members
    When 12 members are added to the group
    Then the group has 112 members

  Scenario: Removing members decreases a group's population by the exact amount removed
    Given a population group with 100 members
    When 15 members are removed from the group
    Then the group has 85 members

  Scenario: Removing more members than exist is rejected
    Given a population group with 10 members
    When removing 15 members from the group is attempted
    Then the removal is rejected
    And the group still has 10 members

  Scenario: Moving members between age cohorts preserves the group's total population
    Given a population group with 40 youth and 60 working-age members
    When 5 members transition from youth to working-age
    Then the group has 35 youth and 65 working-age members
    And the group's total population remains 100

  Scenario: Transferring members between groups preserves total population across both groups
    Given a manual workers group with 80 members and a service workers group with 50 members
    When 10 members transfer from manual workers to service workers
    Then manual workers has 70 members and service workers has 60 members
    And total population across both groups remains 130

  Scenario: Transferring more members than exist in the source group is rejected
    Given a manual workers group with 10 members and a service workers group with 50 members
    When transferring 20 members from manual workers to service workers is attempted
    Then the transfer is rejected
    And manual workers still has 10 members and service workers still has 50 members
