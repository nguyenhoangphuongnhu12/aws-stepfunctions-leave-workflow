import os
import urllib.parse
from datetime import datetime, timezone

import boto3

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")


def lambda_handler(event, context):
    table_name = os.environ["TABLE_NAME"]
    manager_topic_arn = os.environ["MANAGER_TOPIC_ARN"]
    api_base_url = os.environ["API_BASE_URL"].rstrip("/")

    request_id = event.get("requestId")
    task_token = event.get("taskToken")
    employee_name = event.get("employeeName", "")
    leave_type = event.get("leaveType", "")
    start_date = event.get("startDate", "")
    end_date = event.get("endDate", "")
    reason = event.get("reason", "")

    if not request_id or not task_token:
        raise ValueError("Thieu requestId hoac taskToken trong du lieu dau vao")

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Luu taskToken truoc khi gui email, chi khi don ton tai va con PENDING
    dynamodb.Table(table_name).update_item(
        Key={"requestId": request_id},
        UpdateExpression="SET taskToken = :token, updatedAt = :updated_at",
        ConditionExpression="#status = :pending",
        ExpressionAttributeNames={"#status": "status"},
        ExpressionAttributeValues={
            ":token": task_token,
            ":updated_at": now_iso,
            ":pending": "PENDING",
        },
    )

    # 2. Ma hoa URL cho taskToken va ghep 2 lien ket Approve / Reject
    encoded_token = urllib.parse.quote(task_token, safe="")
    base = f"{api_base_url}/decision?requestId={request_id}"
    approve_url = f"{base}&decision=APPROVED&taskToken={encoded_token}"
    reject_url = f"{base}&decision=REJECTED&taskToken={encoded_token}"

    # 3. Gui email yeu cau phe duyet qua SNS ManagerApprovalTopic
    message = (
        "Xin chao Quan ly,\n\n"
        "Ban co mot yeu cau nghi phep moi can phe duyet:\n"
        f"- Ma don: {request_id}\n"
        f"- Nhan vien: {employee_name}\n"
        f"- Loai nghi phep: {leave_type}\n"
        f"- Thoi gian nghi: Tu {start_date} den {end_date}\n"
        f"- Ly do: {reason}\n\n"
        "Vui long chon mot trong hai lien ket ben duoi de xu ly "
        "(hieu luc trong thoi han quy dinh):\n"
        f"- PHE DUYET (Approve): {approve_url}\n"
        f"- TU CHOI (Reject): {reject_url}"
    )
    response = sns.publish(
        TopicArn=manager_topic_arn,
        Subject=f"[Leave Approval] Yeu cau duyet don nghi phep - {request_id}",
        Message=message,
    )

    return {
        "requestId": request_id,
        "messageId": response.get("MessageId"),
        "message": "Da luu taskToken va gui email yeu cau phe duyet",
    }
