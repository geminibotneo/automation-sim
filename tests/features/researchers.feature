Feature: Researchers and research work
  Researchers are their own mental worker pop performing research work
  (spec research). These scenarios verify 2026 calibration and R&D spending,
  agents automating research before general office work, research output
  growth and downstream technology progress, post-automation stability,
  slow retraining into better-paid research, and loading legacy saves from
  before researchers were added.

  Scenario: Researchers start with calibrated 2026 shares and do mental research work
    Given a newly initialized 2026 world before warmup
    Then researchers make up each region's calibrated share of non-owner workers
    And researchers perform mental "research_work"

  Scenario: 2026 research spending follows regional R&D data and keeps researchers employed
    Given a new world starting in 2026
    Then each region's initial research investment share is within configured bounds and varies by region
    And research spending buys both research work and support work in every region
    And researcher employment is within 7 percentage points of each region's calibrated 2026 employment and research labor fill is above 97%

  Scenario: Agents automate research work before general office work
    Given a new world starting in 2026
    And the 2026 to 2050 baseline simulation
    Then agents start with higher capability in "research_work" than in "knowledge_work" in every region
    And in the baseline "research_work" reaches 96% capability before "knowledge_work" in every region and worldwide

  Scenario: Research output more than doubles once agents take on research
    Given the 2026 to 2050 baseline simulation
    Then during 2035 agents perform more than 50% of research work in every region
    And average 2035 research output is more than 2 times 2026 levels worldwide and in every region

  Scenario: Higher research funding produces more research output and faster technology growth
    Given a new world starting in 2026
    When "europe" sets lever "rd_funding" to 0.2 and both funded and unfunded worlds run for 1 year
    Then "europe" produces more research units than the unfunded world
    And "europe" reaches higher agent, robot, and production tech levels than the unfunded world

  Scenario: Displaced researchers remain numerically stable and shrink after automation
    Given the 2026 to 2050 baseline simulation
    Then researcher wages stay finite and positive and employment stays within 0 to 100% through 2050 in every region
    And the worldwide researcher workforce shrinks by 2050 after research automates

  Scenario: Knowledge workers do not retrain into research that pays no more than its usual premium
    Given 100 jobless "knowledge_work" workers
    When "research_work" pays 0% more than its 2026 premium over "knowledge_work"
    Then 0 workers retrain from "knowledge_work" into "research_work"

  Scenario: Jobless knowledge workers retrain slowly into better-paid research
    Given 100 jobless "knowledge_work" workers
    When "research_work" pays 100% more than its 2026 premium over "knowledge_work"
    Then research has the slowest retraining entry rate of all worker pops
    And fewer than 10 workers retrain from "knowledge_work" into "research_work" in a week at the research retraining rate

  Scenario: Pre-researchers saves carve researchers out of knowledge workers and continue cleanly
    Given a world simulated for 10 weeks and downgraded to a pre-researchers save
    When the save is loaded
    And the loaded world runs for 5 weeks
    Then loading preserves total regional population and carves researchers out at their calibrated share
    And unemployment stays finite, research wage history has an entry for every simulated week, and money is conserved on every tick

  Scenario: Older saves without household or researcher fields load with preserved taxes and default researcher tax
    Given a world simulated for 1 week and downgraded to an older save without household or researcher fields
    And the save has global "knowledge_workers" income tax set to 0.35
    When the save is loaded
    And the loaded world runs for 1 week
    Then age cohorts sum to each pop's population
    And global "knowledge_workers" income tax remains 0.35
    And global "researchers" income tax uses the configured default
