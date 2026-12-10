Feature: Wiki and documentation consistency
  The wiki stays in sync with the game's levers, indicators, API routes,
  design specs, navigation, and builds cleanly without broken links (spec wiki).

  Scenario: Every lever is explained on the levers page
    Given the game configuration
    Then every configured lever has a section on the levers documentation page

  Scenario: Every recorded indicator is described once in metrics metadata
    Given the list of indicators recorded by the simulation
    Then every recorded indicator matches exactly one entry in metrics metadata

  Scenario: Every metrics metadata entry matches a live indicator and has required fields
    Given the list of indicators recorded by the simulation
    Then every metrics metadata entry matches at least one recorded indicator
    And every metrics metadata entry defines group, description, unit, and world fields

  Scenario: Every public API route is documented
    Given the game server API routes
    Then every API route appears on the developer API documentation page

  Scenario: Every design spec is listed in the wiki navigation
    Given the design spec files
    Then every spec file is included in the wiki navigation

  Scenario: Every static wiki navigation page exists
    Given the wiki navigation configuration
    Then every non-generated page in the wiki navigation exists on disk

  Scenario: The wiki builds cleanly in strict mode
    Given the generated reference and spec wiki pages
    When mkdocs builds the wiki in strict mode
    Then the wiki build succeeds without errors
