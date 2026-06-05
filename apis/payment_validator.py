from typing import Any, Dict, List

ALLOWED_PRICE_TYPES = {"CASH_PRICE", "CREDIT_PRICE"}
REQUIRED_METHOD_FIELDS = {
    "id": int,
    "type": str,
    "title": str,
    "is_clickable": bool,
}
OPTION_REQUIRED_FIELDS = {
    "source_id": int,
    "title": str,
    "credit": int,
    "is_active": bool,
    "is_default": bool,
    "price_type": str,
}


def _type_name(expected_type: type) -> str:
    return {
        int: "int",
        str: "string",
        bool: "bool",
        list: "array",
        dict: "object",
    }.get(expected_type, expected_type.__name__)


def _assert_exact_type(value: Any, expected_type: type, field_path: str, rule: str) -> None:
    # Exact type matters because bool is a subclass of int in Python.
    if type(value) is not expected_type:
        raise AssertionError(
            f"[{rule}] Field '{field_path}' must be {_type_name(expected_type)}, "
            f"but got {type(value).__name__}. Value={value!r}"
        )


def _require_field(obj: Dict[str, Any], field: str, field_path: str, rule: str) -> None:
    if field not in obj:
        raise AssertionError(f"[{rule}] Missing required field '{field_path}.{field}'")


class PaymentValidator:
    """Robot Framework library for checkout payment API contract and business-rule validation."""

    def validate_payment_api_response(self, http_status: int, body: Dict[str, Any]) -> Dict[str, Any]:
        """Validate HTTP status, response schema, and business rules R1-R7.

        Returns a summary dictionary used by BDD step keywords for extra assertions.
        Raises AssertionError with actionable messages on validation failures.
        """
        if int(http_status) != 200:
            raise AssertionError(
                f"[S8] Expected HTTP status 200, but got {http_status}. Response body={body!r}"
            )

        if not isinstance(body, dict):
            raise AssertionError(f"[R1] Response body must be an object, but got {type(body).__name__}")

        _require_field(body, "status", "body", "S8")
        _assert_exact_type(body["status"], int, "body.status", "S8")
        if body["status"] != 200:
            raise AssertionError(f"[S8] Expected body.status=200, but got {body['status']}. Body={body!r}")

        _require_field(body, "payment_methods", "body", "R1")
        _assert_exact_type(body["payment_methods"], list, "body.payment_methods", "R1")

        summary: Dict[str, Any] = {
            "selectable_methods": [],
            "non_selectable_methods": [],
            "eligible_options": [],
            "ineligible_options": [],
            "bnpl_options_count": 0,
        }

        for method_index, method in enumerate(body["payment_methods"]):
            method_path = f"payment_methods[{method_index}]"
            _assert_exact_type(method, dict, method_path, "R1")
            self._validate_method_contract(method, method_path)
            self._validate_method_business_rules(method, method_path, summary)

        return summary

    def _validate_method_contract(self, method: Dict[str, Any], method_path: str) -> None:
        for field, expected_type in REQUIRED_METHOD_FIELDS.items():
            _require_field(method, field, method_path, "R1")
            _assert_exact_type(method[field], expected_type, f"{method_path}.{field}", "R1")

        if "description" in method:
            _assert_exact_type(method["description"], str, f"{method_path}.description", "R1")
        if "source_id" in method:
            _assert_exact_type(method["source_id"], int, f"{method_path}.source_id", "R1")
        if "options" in method:
            _assert_exact_type(method["options"], list, f"{method_path}.options", "R4")
        if "is_wallet" in method:
            _assert_exact_type(method["is_wallet"], bool, f"{method_path}.is_wallet", "R3")

    def _validate_method_business_rules(
        self, method: Dict[str, Any], method_path: str, summary: Dict[str, Any]
    ) -> None:
        method_type = method["type"].lower()
        if method["is_clickable"] is True:
            summary["selectable_methods"].append(method_type)
        else:
            summary["non_selectable_methods"].append(method_type)

        # R3: The provided schema does not define is_wallet, so validate it only when present.
        if "is_wallet" in method and method_type != "wallet" and method["is_wallet"] is not False:
            raise AssertionError(
                f"[R3] {method_path}.is_wallet must be false when type is not wallet. "
                f"type={method['type']!r}, is_wallet={method['is_wallet']!r}"
            )

        if method_type == "bnpl":
            self._validate_bnpl_options(method, method_path, summary)

    def _validate_bnpl_options(self, method: Dict[str, Any], method_path: str, summary: Dict[str, Any]) -> None:
        if "options" not in method:
            raise AssertionError(f"[R4] {method_path}.options is required for BNPL method")

        options: List[Dict[str, Any]] = method["options"]
        if method["is_clickable"] is True and len(options) == 0:
            raise AssertionError(f"[R4] Clickable BNPL method must contain at least one option")

        summary["bnpl_options_count"] = len(options)
        eligible_defaults = 0
        eligible_count = 0

        for option_index, option in enumerate(options):
            option_path = f"{method_path}.options[{option_index}]"
            _assert_exact_type(option, dict, option_path, "R4")
            for field, expected_type in OPTION_REQUIRED_FIELDS.items():
                _require_field(option, field, option_path, "R4")
                _assert_exact_type(option[field], expected_type, f"{option_path}.{field}", "R4")

            if option["price_type"] not in ALLOWED_PRICE_TYPES:
                raise AssertionError(
                    f"[R7] {option_path}.price_type must be one of {sorted(ALLOWED_PRICE_TYPES)}, "
                    f"but got {option['price_type']!r}"
                )

            is_eligible = option["is_active"] is True and option["credit"] > 0
            option_summary = {
                "source_id": option["source_id"],
                "title": option["title"],
                "eligible": is_eligible,
                "reason": "eligible" if is_eligible else "R5: is_active must be true and credit must be > 0",
            }

            if is_eligible:
                eligible_count += 1
                if option["is_default"] is True:
                    eligible_defaults += 1
                summary["eligible_options"].append(option_summary)
            else:
                summary["ineligible_options"].append(option_summary)

        if eligible_count > 0 and eligible_defaults != 1:
            raise AssertionError(
                f"[R6] Exactly one eligible BNPL option must have is_default=true. "
                f"eligible_count={eligible_count}, default_count={eligible_defaults}"
            )

    def option_should_be_ineligible(self, validation_summary: Dict[str, Any], source_id: int) -> None:
        for option in validation_summary.get("ineligible_options", []):
            if int(option["source_id"]) == int(source_id):
                return
        raise AssertionError(
            f"Expected option source_id={source_id} to be ineligible, "
            f"but ineligible_options={validation_summary.get('ineligible_options', [])}"
        )

    def method_should_not_be_selectable(self, validation_summary: Dict[str, Any], method_type: str) -> None:
        normalized_type = method_type.lower()
        if normalized_type not in validation_summary.get("non_selectable_methods", []):
            raise AssertionError(
                f"Expected method type={method_type!r} to be non-selectable, "
                f"but non_selectable_methods={validation_summary.get('non_selectable_methods', [])}"
            )

# Robot Framework imports Python files as module libraries when using
# `Library    ./payment_validator.py`. In that mode Robot exposes module-level
# functions as keywords. The class above keeps the validation logic organized;
# these thin wrappers expose the exact keyword names used by the .robot files.
_VALIDATOR = PaymentValidator()


def validate_payment_api_response(http_status: int, body: Dict[str, Any]) -> Dict[str, Any]:
    """Robot keyword: Validate Payment API Response."""
    return _VALIDATOR.validate_payment_api_response(http_status, body)


def option_should_be_ineligible(validation_summary: Dict[str, Any], source_id: int) -> None:
    """Robot keyword: Option Should Be Ineligible."""
    return _VALIDATOR.option_should_be_ineligible(validation_summary, source_id)


def method_should_not_be_selectable(validation_summary: Dict[str, Any], method_type: str) -> None:
    """Robot keyword: Method Should Not Be Selectable."""
    return _VALIDATOR.method_should_not_be_selectable(validation_summary, method_type)
