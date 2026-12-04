"""Hàm nhỏ để deploy / đọc output / xoá một CloudFormation stack (dùng trong lab này)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from botocore.exceptions import ClientError, WaiterError  # noqa: E402

from common.bedrock import client  # noqa: E402


def outputs(stack_name: str) -> dict:
    """Trả về {OutputKey: OutputValue}; thoát với gợi ý nếu stack chưa tồn tại."""
    cfn = client("cloudformation")
    try:
        stack = cfn.describe_stacks(StackName=stack_name)["Stacks"][0]
    except ClientError as e:
        if "does not exist" in str(e):
            sys.exit(f"❌ Stack {stack_name} chưa tồn tại. Chạy deploy.py trước.")
        raise
    return {o["OutputKey"]: o["OutputValue"] for o in stack.get("Outputs", [])}


def deploy(stack_name: str, template_path: Path, params: dict, tags: dict) -> dict:
    """Tạo stack nếu chưa có, cập nhật nếu đã có; chờ xong rồi trả về outputs."""
    cfn = client("cloudformation")
    args = {
        "StackName": stack_name,
        "TemplateBody": template_path.read_text(encoding="utf-8"),
        "Parameters": [{"ParameterKey": k, "ParameterValue": str(v)} for k, v in params.items()],
        "Capabilities": ["CAPABILITY_IAM"],  # template tạo IAM role (không đặt tên cố định)
        "Tags": [{"Key": k, "Value": v} for k, v in tags.items()],
    }
    try:
        cfn.describe_stacks(StackName=stack_name)
        exists = True
    except ClientError as e:
        if "does not exist" not in str(e):
            raise
        exists = False

    try:
        if exists:
            print(f"🔄 Cập nhật stack {stack_name}…")
            cfn.update_stack(**args)
            waiter = cfn.get_waiter("stack_update_complete")
        else:
            print(f"🚀 Tạo stack {stack_name} (thường mất 1–3 phút)…")
            cfn.create_stack(**args)
            waiter = cfn.get_waiter("stack_create_complete")
        waiter.wait(StackName=stack_name, WaiterConfig={"Delay": 10, "MaxAttempts": 60})
    except ClientError as e:
        if "No updates are to be performed" in str(e):
            print("ℹ️  Template không đổi — không cần cập nhật.")
        else:
            raise
    except WaiterError:
        print_failure_events(stack_name)
        sys.exit("❌ Deploy thất bại. Xem các sự kiện lỗi ở trên.")
    return outputs(stack_name)


def print_failure_events(stack_name: str, limit: int = 10):
    """In các sự kiện *_FAILED gần nhất — nơi CloudFormation ghi lý do lỗi thật sự."""
    cfn = client("cloudformation")
    events = cfn.describe_stack_events(StackName=stack_name)["StackEvents"]
    failed = [e for e in events if e.get("ResourceStatus", "").endswith("FAILED")][:limit]
    for e in failed:
        print(f"   ✗ {e['LogicalResourceId']}: {e.get('ResourceStatusReason', '')}")


def delete(stack_name: str) -> bool:
    """Xoá stack và chờ; trả về True nếu xoá xong."""
    cfn = client("cloudformation")
    cfn.delete_stack(StackName=stack_name)
    print(f"🗑  Đang xoá stack {stack_name}…")
    try:
        cfn.get_waiter("stack_delete_complete").wait(
            StackName=stack_name, WaiterConfig={"Delay": 10, "MaxAttempts": 60}
        )
        return True
    except WaiterError:
        print_failure_events(stack_name)
        return False
