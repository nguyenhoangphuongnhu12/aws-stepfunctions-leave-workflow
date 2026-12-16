import os
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb")
VALID_STATUSES = {"APPROVED", "REJECTED", "OVERDUE", "ERROR"}


def lambda_handler(event, context):
    table = dynamodb.Table(os.environ["TABLE_NAME"])

    request_id = event.get("requestId")
    status = event.get("status")
    reviewer_note = event.get("reviewerNote", "")
    updated_at = event.get("updatedAt") or datetime.now(timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    if not request_id or status not in VALID_STATUSES:
        raise ValueError(f"Du lieu khong hop le: requestId={request_id}, status={status}")

    # APPROVED / REJECTED / OVERDUE: chi can don ton tai, ghi lap an toan khi Retry
    condition = "attribute_exists(requestId)"
    expr_values = {
        ":status": status,
        ":note": reviewer_note,
        ":updated_at": updated_at,
        ":empty_token": "",
    }

    # Rieng ERROR chi ghi khi don van dang PENDING
    if status == "ERROR":
        condition += " AND #st = :pending"
        expr_values[":pending"] = "PENDING"

    try:
        table.update_item(
            Key={"requestId": request_id},
            UpdateExpression=(
                "SET #st = :status, reviewerNote = :note, "
                "updatedAt = :updated_at, taskToken = :empty_token"
            ),
            ConditionExpression=condition,
            ExpressionAttributeNames={"#st": "status"},
            ExpressionAttributeValues=expr_values,
        )
    except ClientError as err:
        is_condition_failed = (
            err.response["Error"]["Code"] == "ConditionalCheckFailedException"
        )
        if status == "ERROR" and is_condition_failed:
            return {
                "requestId": request_id,
                "skipped": True,
                "message": "Bo qua ghi ERROR vi don khong con o trang thai PENDING",
            }
        raise

    return {
        "requestId": request_id,
        "status": status,
        "updatedAt": updated_at,
        "message": f"Da cap nhat trang thai {status} va xoa rong taskToken",
    }