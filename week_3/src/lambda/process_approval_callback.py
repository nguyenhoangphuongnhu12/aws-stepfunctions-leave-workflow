import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, Optional, Tuple

import boto3
from botocore.exceptions import BotoCoreError, ClientError

REGION = "us-east-1"
ALLOWED_DECISIONS = {"APPROVED", "REJECTED"}
NON_RETRYABLE_SFN_ERRORS = {"InvalidToken", "TaskDoesNotExist", "TaskTimedOut"}

dynamodb = boto3.resource("dynamodb", region_name=REGION)
stepfunctions = boto3.client("stepfunctions", region_name=REGION)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _json_response(status_code: int, payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(payload, ensure_ascii=False, default=str),
    }


def _extract_params(event: Dict[str, Any]) -> Tuple[str, str, str]:
    if not isinstance(event, dict):
        return "", "", ""

    qs = event.get("queryStringParameters")
    if isinstance(qs, dict):
        src = qs
    else:
        src = event

    request_id = str(src.get("requestId") or "").strip()
    decision = str(src.get("decision") or "").strip().upper()
    task_token = str(src.get("taskToken") or "").strip()
    return request_id, decision, task_token


def _build_reviewer_note(manager_email: str, decision: str) -> str:
    mgr = manager_email or "manager"
    if decision == "APPROVED":
        return f"Quan ly {mgr} da phe duyet qua email"
    return f"Quan ly {mgr} da tu choi qua email"


def _restore_task_token(table: Any, request_id: str, task_token: str) -> None:
    try:
        table.update_item(
            Key={"requestId": request_id},
            UpdateExpression="SET taskToken = :token, updatedAt = :upd",
            ConditionExpression="#status = :pending",
            ExpressionAttributeNames={"#status": "status"},
            ExpressionAttributeValues={
                ":token": task_token,
                ":upd": _utc_now_iso(),
                ":pending": "PENDING",
            },
        )
    except ClientError:
        pass


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    request_id = "-"  # dat san de nhanh loi som van in duoc log
    table_name = os.environ.get("TABLE_NAME", "").strip()
    if not table_name:
        print(f"status=500 requestId={request_id}")
        return _json_response(500, {"error": "Thieu bien moi truong TABLE_NAME"})

    request_id, decision, task_token = _extract_params(event)

    if not request_id or not task_token or decision not in ALLOWED_DECISIONS:
        print(f"status=400 requestId={request_id}")
        return _json_response(
            400,
            {
                "error": "Thieu hoac sai tham so (yeu cau requestId, decision=APPROVED|REJECTED, taskToken khong rong)"
            },
        )

    table = dynamodb.Table(table_name)
    now_iso = _utc_now_iso()

    # Khoa don bang UpdateItem co dieu kien: giu PENDING, xoa rong taskToken
    try:
        update_resp = table.update_item(
            Key={"requestId": request_id},
            UpdateExpression="SET taskToken = :empty_token, updatedAt = :upd",
            ConditionExpression="#status = :pending AND taskToken = :token",
            ExpressionAttributeNames={"#status": "status"},
            ExpressionAttributeValues={
                ":empty_token": "",
                ":upd": now_iso,
                ":pending": "PENDING",
                ":token": task_token,
            },
            ReturnValues="ALL_NEW",
        )
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code == "ConditionalCheckFailedException":
            print(f"status=409 requestId={request_id}")
            return _json_response(
                409,
                {
                    "error": "Don nghi phep da duoc xu ly, sai taskToken hoac da qua han",
                    "requestId": request_id,
                },
            )
        print(f"status=500 requestId={request_id}")
        return _json_response(
            500,
            {"error": "Loi truy cap DynamoDB", "detail": code},
        )

    attrs = update_resp.get("Attributes", {})
    manager_email = str(attrs.get("managerEmail") or "")
    reviewer_note = _build_reviewer_note(manager_email, decision)

    task_output = {
        "requestId": request_id,
        "decision": decision,
        "reviewerNote": reviewer_note,
        "updatedAt": now_iso,
    }

    try:
        stepfunctions.send_task_success(
            taskToken=task_token,
            output=json.dumps(task_output, ensure_ascii=False),
        )
    except (ClientError, BotoCoreError) as exc:
        # BotoCoreError: loi mang, timeout (khong co exc.response)
        err_code = ""
        if isinstance(exc, ClientError):
            err_code = exc.response.get("Error", {}).get("Code", "")
        if err_code in NON_RETRYABLE_SFN_ERRORS:
            print(f"status=409 requestId={request_id}")
            return _json_response(
                409,
                {
                    "error": "Lien ket phe duyet khong con hieu luc hoac da qua han",
                    "requestId": request_id,
                },
            )
        # Loi tam thoi -> ghi tra taskToken cu (khi don con PENDING) de quan ly bam lai duoc
        _restore_task_token(table, request_id, task_token)
        print(f"status=500 requestId={request_id}")
        return _json_response(
            500,
            {
                "error": "Loi gui ket qua phe duyet ve Step Functions, vui long thu lai",
                "requestId": request_id,
            },
        )

    print(f"status=200 requestId={request_id}")
    return _json_response(
        200,
        {
            "message": "Da ghi nhan quyet dinh phe duyet",
            "requestId": request_id,
            "decision": decision,
            "reviewerNote": reviewer_note,
            "updatedAt": now_iso,
        },
    )
