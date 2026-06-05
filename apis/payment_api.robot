*** Settings ***
Library    RequestsLibrary
Library    JSONLibrary
Library    Collections
Library    Process
Library    OperatingSystem
Library    BuiltIn
Library    ./payment_validator.py

*** Variables ***
${BASE_URL}        http://localhost:8080
${SERVER_LOG}      ${EXECDIR}${/}reports${/}fake_server.log
${SERVER_ERR}      ${EXECDIR}${/}reports${/}fake_server.err

*** Keywords ***
Start Local Payment Fake Server
    [Documentation]    Starts the tiny local fake API server used by the suite.
    Create Directory    ${EXECDIR}${/}reports
    ${server_path}=    Set Variable    ${EXECDIR}${/}fake_server.py
    Start Process    python    ${server_path}    stdout=${SERVER_LOG}    stderr=${SERVER_ERR}    alias=payment_fake_server
    Sleep    1s
    Create Session    checkout    ${BASE_URL}

Stop Local Payment Fake Server
    [Documentation]    Stops the fake API server after suite execution.
    Terminate Process    payment_fake_server    kill=True

Get Payment Response For Scenario
    [Arguments]    ${scenario}
    [Documentation]    Calls GET /payment/?scenario=<scenario>. expected_status=any lets S8 validate diagnostics itself.
    ${params}=    Create Dictionary    scenario=${scenario}    CellNumber=09120000000
    ${response}=    GET On Session    checkout    /payment/    params=${params}    expected_status=any
    ${body}=    Evaluate    $response.json()
    RETURN    ${response.status_code}    ${body}
