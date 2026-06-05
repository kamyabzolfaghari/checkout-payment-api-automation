*** Settings ***
Documentation     BDD-style scenarios for checkout payment API contract and business rules.
Resource          ../steps/payment_steps.robot
Suite Setup       Start Local Payment Fake Server
Suite Teardown    Stop Local Payment Fake Server
Test Tags         api    checkout    payment

*** Test Cases ***
S1 Happy Path - Online Wallet And BNPL Are Valid
    [Tags]    positive    R1    R2    R4    R5    R6    R7
    Given Payment Scenario "happy_path" Is Requested
    When Payment Response Is Validated
    Then Validation Should Pass

S2 BNPL Blocked - Non Clickable BNPL May Have Empty Options
    [Tags]    positive    R2    R4
    Given Payment Scenario "bnpl_blocked" Is Requested
    When Payment Response Is Validated
    Then Validation Should Pass
    And BNPL Method Should Be Non Selectable

S3 Insufficient Credit - Option Is Ineligible
    [Tags]    positive    R5
    Given Payment Scenario "insufficient_credit" Is Requested
    When Payment Response Is Validated
    Then Validation Should Pass
    And Option "386" Should Be Ineligible

S4 Non Active Option - Option Is Ineligible
    [Tags]    positive    R5
    Given Payment Scenario "non_active_option" Is Requested
    When Payment Response Is Validated
    Then Validation Should Pass
    And Option "386" Should Be Ineligible

S5 Multiple Default Eligible Options - Fails R6
    [Tags]    negative    R6
    Given Payment Scenario "multiple_default_options" Is Requested
    When Payment Response Is Validated
    Then Validation Should Fail With Rule "R6"

S6 Missing Required Method Field - Fails R1
    [Tags]    negative    R1
    Given Payment Scenario "missing_required_field" Is Requested
    When Payment Response Is Validated
    Then Validation Should Fail With Rule "R1"

S7 Wrong Field Types - Fails R1
    [Tags]    negative    R1
    Given Payment Scenario "wrong_type" Is Requested
    When Payment Response Is Validated
    Then Validation Should Fail With Rule "R1"

S8 Non Success HTTP - Fails Fast With Diagnostics
    [Tags]    negative    S8
    Given Payment Scenario "non_success_http" Is Requested
    When Payment Response Is Validated
    Then Validation Should Fail With Rule "S8"

S9 Non Success Body Status - Fails Fast With Diagnostics
    [Tags]    negative    S8
    Given Payment Scenario "non_success_body" Is Requested
    When Payment Response Is Validated
    Then Validation Should Fail With Rule "S8"

S10 Invalid Price Type - Fails R7
    [Tags]    negative    R7
    Given Payment Scenario "invalid_price_type" Is Requested
    When Payment Response Is Validated
    Then Validation Should Fail With Rule "R7"
