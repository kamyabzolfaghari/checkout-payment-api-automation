*** Settings ***
Resource    ../apis/payment_api.robot
Library     BuiltIn
Library     Collections

*** Keywords ***
Payment Scenario "${scenario}" Is Requested
    [Documentation]    BDD Given step: request one fixture-backed scenario from the fake API.
    ${http_status}    ${body}=    Get Payment Response For Scenario    ${scenario}
    Set Test Variable    ${HTTP_STATUS}    ${http_status}
    Set Test Variable    ${RESPONSE_BODY}    ${body}
    Log    HTTP status: ${HTTP_STATUS}
    Log    Response body: ${RESPONSE_BODY}

Payment Response Is Validated
    [Documentation]    BDD When step: run contract and business-rule validation.
    ${validation_status}    ${validation_result}=    Run Keyword And Ignore Error
    ...    Validate Payment API Response    ${HTTP_STATUS}    ${RESPONSE_BODY}
    Set Test Variable    ${VALIDATION_STATUS}    ${validation_status}
    Set Test Variable    ${VALIDATION_RESULT}    ${validation_result}
    Log    Validation status: ${VALIDATION_STATUS}
    Log    Validation result: ${VALIDATION_RESULT}

Validation Should Pass
    [Documentation]    BDD Then step for positive/rule-coverage cases.
    Should Be Equal    ${VALIDATION_STATUS}    PASS    msg=Expected validation to pass, but it failed: ${VALIDATION_RESULT}

Validation Should Fail With Rule "${rule_code}"
    [Documentation]    BDD Then step for negative cases. Checks the failure is actionable and rule-specific.
    Should Be Equal    ${VALIDATION_STATUS}    FAIL    msg=Expected validation to fail with ${rule_code}, but it passed.
    Should Contain    ${VALIDATION_RESULT}    [${rule_code}]    msg=Failure did not contain expected rule code ${rule_code}. Actual: ${VALIDATION_RESULT}

BNPL Method Should Be Non Selectable
    [Documentation]    Asserts R2 behavior for blocked BNPL.
    Method Should Not Be Selectable    ${VALIDATION_RESULT}    bnpl

Option "${source_id}" Should Be Ineligible
    [Documentation]    Asserts R5 behavior for a specific BNPL option.
    Option Should Be Ineligible    ${VALIDATION_RESULT}    ${source_id}
