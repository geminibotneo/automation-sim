Feature: Upstream automation throughput scaling
  Verifies that eligible upstream production lines gain throughput with
  automation while respecting labor limits, round-tripping through saves,
  migrating legacy saves, and reporting throughput in the industry view
  (spec automation-throughput).

  Scenario: Throughput scales with prior automation only on eligible lines and stays flat while frozen
    Given a newly initialized 2026 world before warmup
    When throughput is evaluated at 0%, 50%, and 100% prior automation
    Then at 0% automation every production line has throughput 1.0
    And at 50% automation eligible upstream lines reach throughput 1.25 while other lines stay at 1.0
    And at 100% automation eligible upstream lines reach throughput 1.5 while other lines stay at 1.0
    And while frozen during warmup every production line stays at throughput 1.0 even at 100% prior automation

  Scenario: Throughput gains respect labor limits while conserving money
    Given a new world starting in 2026
    When prior automation is set to 1.0 and manual workers and robots are starved to 0
    And the simulation runs for 1 week
    Then "construction_points" output stays below unconstrained capacity in every region
    And money is conserved on the tick

  Scenario: Throughput state round-trips cleanly through saves
    Given a new world starting in 2026
    When prior automation is set to 0.8 and the simulation runs for 1 week
    Then saving and reloading preserves throughput state and produces identical next-week history

  Scenario: Legacy saves without throughput fields load with defaults and step cleanly
    Given a new world starting in 2026
    When a save without throughput fields is loaded and stepped for 1 week
    Then prior automation defaults to 0.0, last throughput defaults to 1.0, and money is conserved

  Scenario: Industry view reports upstream throughput gains and bounded utilization
    Given the 2026 to 2050 baseline simulation
    When the industry view is queried for "north_america"
    Then eligible upstream lines report throughput above 1.0 while non-eligible lines stay at 1.0
    And construction yard utilization stays within normal bounds
