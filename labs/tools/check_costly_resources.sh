#!/usr/bin/env bash
# Liệt kê tài nguyên có thể đang tính tiền sau khi làm lab. CHỈ ĐỌC — script không xoá gì.
# Cách dùng (từ gốc repo):  bash labs/tools/check_costly_resources.sh [region]
# Mỗi lab có cleanup.py / hướng dẫn riêng để xoá; script này chỉ giúp bạn không bỏ sót.

REGION="${1:-${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-1}}}"
AWS="aws --region $REGION --output text"

section() { printf "\n\033[1m== %s\033[0m\n" "$1"; }
run() {
  # $1 = mô tả, phần còn lại = lệnh. In "(trống)" nếu không có kết quả, "(không kiểm tra được)" nếu lỗi.
  local label="$1"; shift
  local out
  if out=$("$@" 2>&1); then
    if [ -z "$(echo "$out" | tr -d '[:space:]')" ] || [ "$out" = "None" ]; then
      echo "  ✅ $label: (trống)"
    else
      echo "  ⚠️  $label:"; echo "$out" | sed 's/^/      /'
    fi
  else
    echo "  ❔ $label: (không kiểm tra được — thiếu quyền hoặc CLI cũ) $(echo "$out" | head -1 | cut -c1-120)"
  fi
}

echo "Kiểm tra tài nguyên lab AIP-C01 ở Region: $REGION"
echo "Tài khoản: $($AWS sts get-caller-identity --query Account 2>/dev/null || echo '?')"

section "Tính phí theo giờ dù không dùng — xoá ngay nếu còn"
run "OpenSearch Serverless collections" $AWS opensearchserverless list-collections --query 'collectionSummaries[].[name,status]'
run "SageMaker endpoints"                $AWS sagemaker list-endpoints --query 'Endpoints[].[EndpointName,EndpointStatus]'
run "SageMaker Studio apps đang chạy"    $AWS sagemaker list-apps --query "Apps[?Status=='InService'].[AppName,AppType,UserProfileName]"
run "Bedrock Provisioned Throughput"     $AWS bedrock list-provisioned-model-throughputs --query 'provisionedModelSummaries[].[provisionedModelName,status]'
run "RDS / Aurora instances"             $AWS rds describe-db-instances --query 'DBInstances[].[DBInstanceIdentifier,DBInstanceClass,DBInstanceStatus]'
run "NAT Gateways"                       $AWS ec2 describe-nat-gateways --filter Name=state,Values=available --query 'NatGateways[].[NatGatewayId,VpcId]'
run "EC2 instances đang chạy"            $AWS ec2 describe-instances --filters Name=instance-state-name,Values=running --query 'Reservations[].Instances[].[InstanceId,InstanceType]'

section "Tính phí theo lưu trữ / theo lượt — nên xoá khi xong lab"
run "Bedrock Knowledge Bases"            $AWS bedrock-agent list-knowledge-bases --query 'knowledgeBaseSummaries[].[name,knowledgeBaseId,status]'
run "S3 vector buckets"                  $AWS s3vectors list-vector-buckets --query 'vectorBuckets[].vectorBucketName'
run "Bedrock AgentCore runtimes"         $AWS bedrock-agentcore-control list-agent-runtimes --query 'agentRuntimes[].[agentRuntimeName,status]'
run "Bedrock Agents (classic)"           $AWS bedrock-agent list-agents --query 'agentSummaries[].[agentName,agentStatus]'
run "S3 buckets tên bắt đầu aipc01-"     $AWS s3api list-buckets --query "Buckets[?starts_with(Name, 'aipc01-')].Name"
run "CloudFormation stacks aipc01-*"     $AWS cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE ROLLBACK_COMPLETE UPDATE_ROLLBACK_COMPLETE --query "StackSummaries[?starts_with(StackName, 'aipc01-')].[StackName,StackStatus]"
run "CloudWatch log groups aipc01-*"     $AWS logs describe-log-groups --log-group-name-prefix aipc01 --query 'logGroups[].[logGroupName,storedBytes]'

section "Miễn phí khi không dùng — chỉ để dọn cho gọn"
run "Bedrock Guardrails"                 $AWS bedrock list-guardrails --query 'guardrails[].[name,id]'
run "Bedrock Prompt Management"          $AWS bedrock-agent list-prompts --query 'promptSummaries[].[name,id]'
run "Model invocation logging"           $AWS bedrock get-model-invocation-logging-configuration --query 'loggingConfig.cloudWatchConfig.logGroupName'

echo
echo "⚠️ = còn tài nguyên. Xoá bằng cleanup của lab tương ứng (xem labs/README.md)."
echo "Lưu ý: script chỉ kiểm tra Region $REGION. Nếu từng đổi Region khi làm lab, chạy lại với: bash $0 <region>"
