Feature: Data-driven worker pops and retraining
  Worker pops are defined in YAML data rather than hardcoded in simulation
  code (spec worker-pops). These scenarios verify adding a new worker pop via
  data files only, population accounting, retraining rules, automation
  capability difficulty, and loading pre-worker-pops saves.

  Scenario: Adding a new worker pop in YAML works without code changes
    Given a world configured in YAML with an extra easier "testers" mental worker pop assigned to research
    When the extra-pop world runs for 12 weeks
    Then the configured pop types include "testers"
    And money is conserved and "testers" population stays finite and positive across all ticks
    And all standard per-pop and per-work indicators are recorded for "testers" and "test_work"
    And research demands "test_work", agents perform part of it, and agents have higher capability in "test_work" than in "knowledge_work"

  Scenario: Population and employment invariants hold with an extra YAML worker pop
    Given a world configured in YAML with an extra easier "testers" mental worker pop assigned to research
    When the extra-pop world runs for 12 weeks
    Then age cohorts sum to each pop's population
    And employment never exceeds population and all pop counts stay nonnegative

  Scenario: Two-pop retraining matches the pairwise shortage rule
    Given two worker pops with jobless pools and open job gaps across two regions
    When weekly retraining is computed
    Then flows between the two pops equal each target's rate times the minimum of its gap and the other pop's jobless count
    And no workers retrain into their own pop

  Scenario: Retraining flows only toward pops with open jobs and splits proportionally across sources
    Given three worker pops where only the second pop has open jobs
    When weekly retraining is computed with a boost of 2.0
    Then nobody retrains into pops without open jobs
    And total inflow into the second pop reflects the 2.0 boost and stays within its boosted rate times its job gap
    And inflows from the other pops are proportional to their jobless counts

  Scenario: Lower capability difficulty makes agents capable earlier
    Given the default agent technology parameters
    When agent capability is evaluated across tech levels
    Then capability with difficulty 0.6 exceeds capability with difficulty 1.0 across tech levels
    And difficulty 1.0 matches the default capability curve

  Scenario: Legacy saves from before worker pops load and continue under new indicator names
    Given a world simulated for 4 weeks and downgraded to a pre-worker-pops save
    When the pre-worker-pops save is loaded and run for 3 weeks
    Then legacy labor arrays and renamed indicators are migrated cleanly
    And knowledge wage history has an entry for every simulated week, unemployment stays finite, and money is conserved
