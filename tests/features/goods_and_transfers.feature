Feature: Goods conservation and transfers
  Physical goods are created by production, removed by consumption or spoilage,
  and moved between regions or inventories exclusively through transfers. Every
  transfer moves an exact quantity from one inventory to another so global net
  exports sum to zero by construction. Unlike money, goods cannot go negative.

  Scenario: A valid transfer moves goods between inventories without changing total stock
    Given two inventories holding 100 and 40 units of food
    When 30 units of food are transferred from the first inventory to the second
    Then the first inventory holds 70 units and the second holds 70 units
    And total food across both inventories remains 140 units
    And net exports across both inventories sum to 0

  Scenario: A transfer exceeding available stock is rejected
    Given two inventories holding 20 and 40 units of food
    When a transfer of 30 units of food is attempted from the first inventory to the second
    Then the transfer is rejected
    And inventory holdings remain 20 and 40 units

  Scenario: A negative goods transfer is rejected
    Given two inventories holding 100 and 40 units of food
    When a transfer of -10 units of food is attempted from the first inventory to the second
    Then the transfer is rejected
    And inventory holdings remain 100 and 40 units

  Scenario: Removing goods cannot take an inventory below zero
    Given an inventory holding 25 units of food
    When removing 40 units of food is attempted
    Then the removal is rejected
    And the inventory still holds 25 units
