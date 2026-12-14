Feature: Money conservation and transfers
  Money moves between entities (households, owners, and governments) only
  through the transfer ledger. Every transfer moves an exact amount from one
  account to another so total signed money never changes. Temporary negative
  balances (debt) are allowed at the accounting level.

  Scenario: A valid transfer moves money between accounts without changing total money
    Given a ledger with two accounts holding 100 and 50 credits
    When 30 credits are transferred from the first account to the second
    Then the first account holds 70 credits and the second holds 80 credits
    And total signed money across all accounts remains 150 credits

  Scenario: A transfer may take an account into debt while preserving total signed money
    Given a ledger with two accounts holding 20 and 50 credits
    When 50 credits are transferred from the first account to the second
    Then the first account holds -30 credits and the second holds 100 credits
    And total signed money across all accounts remains 70 credits

  Scenario: A transfer of zero credits leaves all balances unchanged
    Given a ledger with two accounts holding 100 and 50 credits
    When 0 credits are transferred from the first account to the second
    Then account balances remain 100 and 50 credits

  Scenario: A negative transfer amount is rejected
    Given a ledger with two accounts holding 100 and 50 credits
    When a transfer of -10 credits is attempted from the first account to the second
    Then the transfer is rejected
    And account balances remain 100 and 50 credits
