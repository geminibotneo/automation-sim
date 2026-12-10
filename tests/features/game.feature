Feature: Game loop and policy batch controls
  Verifies stepping the live game, atomic validation of lever change batches,
  and snapshot consistency for concurrent dashboard reads.

  Scenario: Advancing time defaults to one week and rejects zero weeks
    Given a new game session
    When advancing time by 0 weeks is requested
    Then the game rejects the request and remains at tick 0
    When advancing time with the default duration is requested
    Then the game advances to tick 1

  Scenario: An invalid lever batch leaves existing policy unchanged and clearing removes regional overrides
    Given a new game session
    When regional lever "basic_income" for "europe" is set to 0.1
    And mixed valid and invalid lever batches targeting "basic_income" for "europe" are submitted
    Then every invalid batch is rejected and "basic_income" for "europe" remains 0.1
    When regional lever "basic_income" for "europe" is cleared
    Then "europe" has no regional override for "basic_income" and reverts to the global value

  Scenario: Concurrent dashboard reads always observe complete weeks during multi-week advance
    Given a new game session
    When the game advances 4 weeks while a dashboard reader polls state concurrently
    Then every observed snapshot has matching history lengths across all indicators
    And intermediate ticks 1 through 3 are observed and the advance completes at tick 4
