Feature: Server version reporting and self-restart
  The game server reports its Git commit version and can restart itself with
  the same uvicorn command (spec version-and-restart).

  Scenario: Version metadata reflects the current git commit
    When version metadata is queried
    Then it includes a non-empty commit hash and a matching label with modified suffix when dirty
    And the commit date is a valid YYYY-MM-DD date

  Scenario: The version endpoint exposes commit and startup timestamp
    Given the game server API
    When GET "/api/version" is requested
    Then the server responds with status 200
    And the response reports the current git commit and a startup timestamp

  Scenario: Restart refuses to run outside uvicorn
    Given a running game server invoked outside uvicorn
    When POST "/api/restart" is requested
    Then the server responds with status 409

  Scenario: Restart stops the game, notifies clients, and reruns the uvicorn CLI command
    Given a running game server launched via uvicorn CLI
    When POST "/api/restart" is requested
    Then the server responds with status 200
    And the restart response succeeds, the game stops, and a restarting event is published
    And the scheduled restart command reruns uvicorn with the same arguments

  Scenario: Restart also resolves python module uvicorn invocations
    Given a running game server launched via python module uvicorn
    When POST "/api/restart" is requested
    Then the server responds with status 200
    And the scheduled restart command reruns uvicorn with the same module arguments
