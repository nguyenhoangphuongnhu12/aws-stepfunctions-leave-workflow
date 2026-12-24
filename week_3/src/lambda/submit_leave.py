import json
import os
import re
import secrets
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import boto3
from botocore.exceptions import BotoCoreError, ClientError

REGION = "us-east-1"
ALLOWED_LEAVE_TYPES = {"ANNUAL", "SICK", "PERSONAL"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9_-]{3,64}$")

dynamodb = boto3.resource("dynamodb", region_name=REGION)
stepfunctions = boto3.client("stepfunctions", region_name=REGION)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _utc_date_compact() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d")


def _json_response(status_code: int, payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(payload, ensure_ascii=False, default=str),
    }


def _parse_body(event: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    if not isinstance(event, dict):
        return None, "Du lieu yeu cau khong hop le"

    raw_body = event.get("body")
    if raw_body is None:
        candidate_keys = {
            "employeeId", "employeeName", "employeeEmail",
            "managerEmail", "leaveType", "startDate", "endDate", "reason"
        }
        if any(k in event for k in candidate_keys):
            return event, None
        return None, "Thieu body yeu cau"

    if isinstance(raw_body, dict):
        return raw_body, None

    if not isinstance(raw_body, str) or not raw_body.strip():
        return None, "Body yeu cau rong hoac khong phai chuoi JSON"

    try:
        parsed = json.loads(raw_body)
    except json.JSONDecodeError:
        return None, "Body khong phai dinh dang JSON hop le"

    if not isinstance(parsed, dict):
        return None, "JSON body phai la mot doi tuong"

    return parsed, None


def _validate_payload(data: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    errors: List[str] = []
    cleaned: Dict[str, Any] = {}

    required_str_fields = [
        "employeeId",
        "employeeName",
        "employeeEmail",
        "managerEmail",
        "leaveType",
        "startDate",
        "endDate",
        "reason",
    ]

    for field in required_str_fields:
        val = data.get(field)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"Thieu hoac sai kieu truong bat buoc: {field}")
        else:
            cleaned[field] = val.strip()

    if "employeeEmail" in cleaned and not EMAIL_RE.match(cleaned["employeeEmail"]):
        errors.append("employeeEmail khong dung dinh dang email")

    if "managerEmail" in cleaned and not EMAIL_RE.match(cleaned["managerEmail"]):
        errors.append("managerEmail khong dung dinh dang email")

    if "leaveType" in cleaned:
        leave_type_upper = cleaned["leaveType"].upper()
        if leave_type_upper not in ALLOWED_LEAVE_TYPES:
            errors.append("leaveType phai la mot trong cac gia tri: ANNUAL, SICK, PERSONAL")
        else:
            cleaned["leaveType"] = leave_type_upper

    for date_field in ("startDate", "endDate"):
        if date_field in cleaned:
            d_str = cleaned[date_field]
            if not DATE_RE.match(d_str):
                errors.append(f"{date_field} phai theo dinh dang YYYY-MM-DD")
            else:
                try:
                    datetime.strptime(d_str, "%Y-%m-%d")
                except ValueError:
                    errors.append(f"{date_field} khong phai ngay hop le")

    if "startDate" in cleaned and "endDate" in cleaned:
        if DATE_RE.match(cleaned["startDate"]) and DATE_RE.match(cleaned["endDate"]):
            if cleaned["startDate"] > cleaned["endDate"]:
                errors.append("startDate khong duoc lon hon endDate")

    return cleaned, errors


def _get_timeout_seconds() -> int:
    raw_timeout = os.environ.get("TIMEOUT_SECONDS", "300").strip()
    try:
        val = int(raw_timeout)
        if val <= 0:
            return 300
        return val
    except ValueError:
        return 300


def _generate_request_id() -> str:
    suffix = "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(4))
    return f"REQ-{_utc_date_compact()}-{suffix}"


def _build_execution_arn(state_machine_arn: str, request_id: str) -> str:
    if ":stateMachine:" in state_machine_arn:
        prefix, rest = state_machine_arn.split(":stateMachine:", 1)
        machine_name = rest.split(":", 1)[0]
        return f"{prefix}:execution:{machine_name}:{request_id}"
    return f"{state_machine_arn}:execution:{request_id}"


def _mark_request_error(table: Any, request_id: str, reason_note: str, updated_at: str) -> None:
    try:
        table.update_item(
            Key={"requestId": request_id},
            UpdateExpression=(
                "SET #status = :err_status, taskToken = :empty_token, "
                "reviewerNote = :note, updatedAt = :updated_at"
            ),
            ConditionExpression="#status = :pending_status",
            ExpressionAttributeNames={"#status": "status"},
            ExpressionAttributeValues={
                ":err_status": "ERROR",
                ":empty_token": "",
                ":note": reason_note,
                ":updated_at": updated_at,
                ":pending_status": "PENDING",
            },
        )
    except ClientError:
        pass


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    request_id = "-"  # dat san de nhanh loi som van in duoc log
    table_name = os.environ.get("TABLE_NAME", "").strip()
    state_machine_arn = os.environ.get("STATE_MACHINE_ARN", "").strip()
    timeout_seconds = _get_timeout_seconds()

    if not table_name:
        print(f"status=500 requestId={request_id}")
        return _json_response(500, {"error": "Thieu bien moi truong TABLE_NAME"})

    payload, parse_err = _parse_body(event)
    if parse_err:
        print(f"status=400 requestId={request_id}")
        return _json_response(400, {"error": parse_err})

    cleaned, validation_errors = _validate_payload(payload)
    if validation_errors:
        print(f"status=400 requestId={request_id}")
        return _json_response(
            400,
            {
                "error": "Du lieu don nghi phep khong hop le",
                "details": validation_errors,
            },
        )

    table = dynamodb.Table(table_name)
    now_iso = _utc_now_iso()

    custom_req_id = payload.get("requestId")
    if isinstance(custom_req_id, str) and custom_req_id.strip():
        req_candidate = custom_req_id.strip()
        if not REQUEST_ID_RE.match(req_candidate):
            print(f"status=400 requestId={request_id}")
            return _json_response(400, {"error": "requestId khong hop le"})
        request_id = req_candidate
        max_attempts = 1
    else:
        request_id = _generate_request_id()
        max_attempts = 5

    execution_arn = _build_execution_arn(state_machine_arn, request_id) if state_machine_arn else ""

    item: Dict[str, Any] = {
        "requestId": request_id,
        "employeeId": cleaned["employeeId"],
        "employeeName": cleaned["employeeName"],
        "employeeEmail": cleaned["employeeEmail"],
        "managerEmail": cleaned["managerEmail"],
        "leaveType": cleaned["leaveType"],
        "startDate": cleaned["startDate"],
        "endDate": cleaned["endDate"],
        "reason": cleaned["reason"],
        "status": "PENDING",
        "taskToken": "",
        "executionArn": execution_arn,
        "reviewerNote": "",
        "createdAt": now_iso,
        "updatedAt": now_iso,
    }

    saved = False
    for _ in range(max_attempts):
        try:
            table.put_item(
                Item=item,
                ConditionExpression="attribute_not_exists(requestId)",
            )
            saved = True
            break
        except ClientError as exc:
            code = exc.response.get("Error", {}).get("Code", "")
            if code == "ConditionalCheckFailedException":
                if custom_req_id:
                    print(f"status=409 requestId={request_id}")
                    return _json_response(
                        409,
                        {"error": "Ma don requestId da ton tai", "requestId": request_id},
                    )
                request_id = _generate_request_id()
                item["requestId"] = request_id
                if state_machine_arn:
                    item["executionArn"] = _build_execution_arn(state_machine_arn, request_id)
            else:
                print(f"status=500 requestId={request_id}")
                return _json_response(
                    500,
                    {"error": "Loi ghi du lieu vao DynamoDB", "detail": code},
                )

    if not saved:
        print(f"status=500 requestId={request_id}")
        return _json_response(500, {"error": "Khong the sinh ma don duy nhat"})

    sfn_input: Dict[str, Any] = {
        "requestId": request_id,
        "employeeId": cleaned["employeeId"],
        "employeeName": cleaned["employeeName"],
        "employeeEmail": cleaned["employeeEmail"],
        "managerEmail": cleaned["managerEmail"],
        "leaveType": cleaned["leaveType"],
        "startDate": cleaned["startDate"],
        "endDate": cleaned["endDate"],
        "reason": cleaned["reason"],
        "status": "PENDING",
        "createdAt": now_iso,
        "timeoutSeconds": int(timeout_seconds),
    }

    try:
        resp = stepfunctions.start_execution(
            stateMachineArn=state_machine_arn,
            name=request_id,
            input=json.dumps(sfn_input, ensure_ascii=False),
        )
        actual_exec_arn = resp.get("executionArn", execution_arn)
        if actual_exec_arn and actual_exec_arn != execution_arn:
            try:
                table.update_item(
                    Key={"requestId": request_id},
                    UpdateExpression="SET executionArn = :arn, updatedAt = :upd",
                    ExpressionAttributeValues={
                        ":arn": actual_exec_arn,
                        ":upd": _utc_now_iso(),
                    },
                )
            except ClientError:
                pass
    except (ClientError, BotoCoreError) as exc:
        # BotoCoreError: loi mang, timeout, ARN rong (khong co exc.response)
        if isinstance(exc, ClientError):
            err_code = exc.response.get("Error", {}).get("Code", "StepFunctionsError")
        else:
            err_code = type(exc).__name__
        _mark_request_error(
            table=table,
            request_id=request_id,
            reason_note=f"Loi khoi chay Step Functions ({err_code})",
            updated_at=_utc_now_iso(),
        )
        print(f"status=500 requestId={request_id}")
        return _json_response(
            500,
            {
                "error": "Khong the khoi chay quy trinh phe duyet",
                "requestId": request_id,
                "status": "ERROR",
            },
        )

    print(f"status=201 requestId={request_id}")
    return _json_response(
        201,
        {
            "message": "Da tiep nhan don nghi phep",
            "requestId": request_id,
            "status": "PENDING",
            "createdAt": now_iso,
        },
    )
