Feature: Underemployment, quitting and staffing
  Employment is at will on both sides: firms keep jobs for the work humans recently did and let
  anyone beyond it go, workers quit when the benefit pays more than a full week's wage, and the
  unemployment benefit pays for unworked time, whether someone is jobless or has too few hours
  (spec underemployment).

  Scenario: Working never pays less than the benefit while a full week's wage beats it
    Given the baseline at year 5
    When the world runs for 104 weeks, recording household incomes every 4 weeks
    Then within every worker pop and region where a full week's wage after tax is at least the benefit, employed households get at least as much per person as jobless ones

  Scenario: Idle hours are paid like joblessness and surplus workers are let go
    Given a new world starting in 2026
    When everyone in every worker pop is given a job and the simulation runs for 1 week
    Then the benefit for each idle full-time equivalent equals the benefit for each jobless worker
    And employment falls back to the jobs kept, without laying off anyone who worked that week

  Scenario: Workers quit in proportion to the benefit's lead over their wage
    Given a new world starting in 2026
    When the unemployment benefit is raised to 1.5 and the simulation runs for 1 week
    Then pops whose wage the benefit beats by 100% or more all quit and nobody is hired into them
    And pops the benefit beats by less lose that share of the employed who weren't laid off
    And pops the benefit doesn't beat don't quit

  Scenario: The staffing average round-trips through saves
    Given the baseline at year 5
    Then saving and reloading preserves the staffing average and produces identical next-week history
    And a save without the staffing average loads and steps with money conserved
