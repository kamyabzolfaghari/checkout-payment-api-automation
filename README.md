# Checkout Payment API Automation

This project is a Robot Framework API automation suite for testing the checkout payment endpoint.

The goal is to validate the payment API response structure and the main business rules related to payment methods and BNPL options.

## API under test

The task describes this endpoint:

```http
GET /payment/?CellNumber=<string>
```

A real backend environment was not required for this task.
For local execution, this project uses a small fake server.

The fake server reads sample JSON responses from the `testdata/` folder and returns them through:

```http
/payment/
```

Example request:

```http
http://localhost:8080/payment/?scenario=happy_path&CellNumber=09120000000
```

## Project structure

```text
checkout-payment-api-automation/
├── features/
│   └── payment_rules.feature.robot
├── steps/
│   └── payment_steps.robot
├── apis/
│   ├── payment_api.robot
│   └── payment_validator.py
├── testdata/
│   ├── happy_path.json
│   ├── bnpl_blocked.json
│   ├── insufficient_credit.json
│   ├── non_active_option.json
│   ├── multiple_default_options.json
│   ├── missing_required_field.json
│   ├── wrong_type.json
│   ├── non_success_http.json
│   ├── non_success_body.json
│   └── invalid_price_type.json
├── fake_server.py
├── requirements.txt
├── reports/
└── .github/workflows/robot-tests.yml
```

## What is tested

The suite validates:

- Required fields in the API response
- Field data types
- Payment method clickability
- BNPL option eligibility
- Default BNPL option rule
- Allowed `price_type` values
- Negative cases such as missing fields, wrong types, HTTP 500, and non-success body status

## Business rules covered

### R1 - Payment methods contract

`payment_methods` must be an array.

Each payment method must contain:

- `id`
- `type`
- `title`
- `is_clickable`

The expected data types are also checked.

### R2 - Method clickability

A payment method is selectable only when:

```text
is_clickable = true
```

### R3 - Wallet rule

The task mentions `is_wallet`, but this field is not part of the provided response schema.

Assumption:

- `type=wallet` is used to identify wallet methods.
- If `is_wallet` exists in the response, then it must be `false` when `type` is not `wallet`.

### R4 - BNPL options

For BNPL methods:

- `options` must exist.
- `options` must be an array.
- If BNPL is clickable, options must not be empty.
- If BNPL is not clickable, options may be empty.

### R5 - BNPL option eligibility

A BNPL option is eligible only when:

```text
is_active = true
credit > 0
```

### R6 - Default eligible option

If there is at least one eligible BNPL option, exactly one eligible option must have:

```text
is_default = true
```

### R7 - Price type

`price_type` must be one of:

```text
CASH_PRICE
CREDIT_PRICE
```

The check is case-sensitive.

## Test cases

| ID | Scenario | Expected result |
|---|---|---|
| S1 | Happy path with online, wallet, and BNPL | Pass |
| S2 | BNPL is not clickable and options are empty | Pass |
| S3 | BNPL option has `credit=0` | Option is ineligible |
| S4 | BNPL option has `is_active=false` | Option is ineligible |
| S5 | Multiple eligible options have `is_default=true` | Fail with R6 |
| S6 | Required method field is missing | Fail with R1 |
| S7 | Field type is wrong | Fail with R1 |
| S8 | HTTP status is 500 | Fail with S8 |
| S9 | Body status is not 200 | Fail with S8 |
| S10 | Invalid `price_type` | Fail with R7 |

The task required at least 8 test cases. This project includes 10 test cases.

## How to install

Python 3.10+ is recommended.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

Windows:

```bash
.venv\Scripts\activate
```

Linux/Mac:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

If PyPI is not reachable, a package mirror can be used, for example:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com --default-timeout=120
```

## How to run

From the project root, run:

```bash
robot --outputdir reports features
```

On Windows, the suite can also be run without activating the virtual environment:

```powershell
.\.venv\Scripts\python.exe -m robot --outputdir reports features
```

## Reports

After execution, Robot Framework generates:

```text
reports/report.html
reports/log.html
reports/output.xml
```

`report.html` shows the summary of the test execution.

`log.html` shows detailed execution logs for each scenario.

## Assumptions

- A real backend environment is not required.
- A local fake server is used for repeatable local execution.
- Both HTTP status and body `status` must be successful.
- BNPL is identified by `type=bnpl`.
- Pricing calculation is not validated because it is out of scope.
- UI automation and actual payment processing are out of scope.

## CI

A simple GitHub Actions workflow is included in:

```text
.github/workflows/robot-tests.yml
```

It installs dependencies, runs the Robot tests, and uploads the Robot reports.
