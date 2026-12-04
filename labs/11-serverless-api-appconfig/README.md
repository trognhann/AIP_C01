# Lab 11 – API serverless + đổi model bằng AppConfig

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 7 | ~60 phút | < $0.05 (Lambda, HTTP API, AppConfig ở mức lab gần như miễn phí; vài chục lần gọi Nova) | CloudFormation: HTTP API + Lambda + AppConfig + IAM |

**Exam tasks:** 1.2.2, 2.3.2, 2.3.3, 2.4.1, 2.4.3, 2.5.1

**Học trước:** Section 7 – "AWS Lambda", "Lambda with Bedrock", "Amazon API Gateway", "Amazon API Gateway and Generative AI Applications", "AWS AppConfig", "Dynamic FM Selection with AppConfig" · Section 5 – "Exponential Backoff and Connection Pooling"
roadmap.sh: [Lambda](https://roadmap.sh/aws/lambda@741vsAPTXJLVUlazFg0q4) · [Cold Start and Limitations](https://roadmap.sh/aws/cold-start-and-limitations@EuOv19jDSj56Cy7PqvtNv) · [API Gateway](https://roadmap.sh/aws/api-gateway@T0dvezPWX6rAiKweT0TkG) · [Roles](https://roadmap.sh/aws/roles@7nI202hX41mI5ms9LZonh) · [Choosing the Right Model](https://roadmap.sh/ai-engineer/choosing-the-right-model@zeWoTtAFEpVXDQzWNsha4) · [Model Differences](https://roadmap.sh/prompt-engineering/model-differences@1qKsFYPIINa0BR91tzWCy) · [REST API Knowledge](https://roadmap.sh/ai-agents/rest-api-knowledge@QtTwecLdvQa8pgELJ6i80)

```
client ──POST──▶ HTTP API ($default) ──▶ Lambda aipc01-genai-api-fn ──Converse──▶ Amazon Bedrock
                                              │  ▲                               (model lấy từ cấu hình)
                       StartConfigurationSession / GetLatestConfiguration (cache 15 giây)
                                              ▼  │
                AWS AppConfig: app aipc01-genai-api / env dev / profile model-config
                (hosted JSON + JSON Schema validator · deployment strategy aipc01-instant)
```

## Mục tiêu
- Deploy một API GenAI serverless hoàn chỉnh bằng CloudFormation (Infrastructure as Code).
- Đổi model và tham số suy luận **lúc runtime** bằng AWS AppConfig — không sửa code, không deploy lại Lambda.
- Thấy hai lớp bảo vệ: validator của AppConfig chặn cấu hình sai, IAM least privilege chặn model ngoài danh sách cho phép.
- Hiểu giới hạn thời gian (HTTP API 30 giây, Lambda đặt 29 giây) và vì sao cần retry có backoff.

## Chuẩn bị
- Đã làm Lab 00 (credentials, venv, Region `us-east-1`), tài khoản gọi được Nova Lite và Nova Pro.
- User/role của bạn cần quyền: CloudFormation, IAM (tạo role), Lambda, API Gateway, AppConfig, CloudWatch Logs.
- Mở sẵn `labs/11-serverless-api-appconfig/template.yaml` để đọc song song.

## Các bước

### Bước 1 – Đọc template (10 phút)
Không chạy gì cả, chỉ đọc `template.yaml` và tìm:
- 6 resource AppConfig: Application → Environment → ConfigurationProfile (có `Validators`) → HostedConfigurationVersion → DeploymentStrategy → Deployment.
- IAM policy `InvokeOnlyAllowedModels`: resource gồm **cả** `foundation-model/...` lẫn `inference-profile/...`.
- Lambda `Timeout: 29` và code inline: hàm `load_config()` cache cấu hình 15 giây.

❓ Vì sao `Timeout` là 29 giây mà không phải 5 phút? (Gợi ý: HTTP API chờ integration tối đa 30 giây.)

### Bước 2 – Deploy
```bash
python labs/11-serverless-api-appconfig/deploy.py
```
Quan sát outputs (`ApiUrl`, `AppId`, `InitialVersion`…). Mở console **AppConfig → aipc01-genai-api → model-config**: version 1 chứa `modelId`.

❓ Model ID nằm ở đâu? Nếu đổi model bằng cách sửa biến môi trường Lambda thì mất gì so với AppConfig (validator, triển khai dần, rollback)?

### Bước 3 – Gọi API
```bash
python labs/11-serverless-api-appconfig/invoke.py
python labs/11-serverless-api-appconfig/invoke.py --bad-request
```
Hoặc dùng curl (lấy URL từ output `ApiUrl`):
```bash
curl -s -X POST "$API_URL" -H 'content-type: application/json' -d '{"question":"What is RAG?"}'
```
Quan sát `modelId`, `latencyMs`, số token. Với `--bad-request`, Lambda trả 400 **trước** khi gọi Bedrock.

❓ Request validation ở tầng API giúp tiết kiệm chi phí và chống lạm dụng thế nào?

### Bước 4 – Đổi model không deploy lại
Mở hai terminal:
```bash
# Terminal 1: hỏi lặp 6 lần, cách nhau 20 giây
python labs/11-serverless-api-appconfig/invoke.py --watch 6
# Terminal 2: chuyển sang LARGE_MODEL_ID (mặc định Nova Pro)
python labs/11-serverless-api-appconfig/switch_model.py
```
Trong vòng ~15 giây sau khi deployment `COMPLETE`, `modelId` trong terminal 1 đổi sang Nova Pro. So sánh latency và chất lượng câu trả lời.

❓ Nếu chỉ muốn 10% traffic dùng model mới trong 20 phút rồi tự rollback khi lỗi tăng, bạn đổi gì? (Gợi ý: deployment strategy canary + CloudWatch alarm làm monitor.)

### Bước 5 – Validator chặn cấu hình sai
```bash
python labs/11-serverless-api-appconfig/switch_model.py --invalid
```
Cấu hình `temperature: 5` vi phạm JSON Schema (`maximum: 1`) nên AppConfig từ chối; API vẫn chạy với cấu hình cũ.

❓ Lỗi cấu hình là nguyên nhân sự cố phổ biến. Validator ở đây đóng vai trò gì trong "safe deployment"?

### Bước 6 – Least privilege cho model
Chuyển sang một model **ngoài** họ Nova mà tài khoản bạn có (Claude, Llama…), gọi API, rồi chuyển về:
```bash
python labs/11-serverless-api-appconfig/switch_model.py --model-id <model-id-ngoài-Nova>
python labs/11-serverless-api-appconfig/invoke.py          # → 502 AccessDeniedException
python labs/11-serverless-api-appconfig/switch_model.py --model-id us.amazon.nova-lite-v1:0
```
IAM role của Lambda chỉ cho gọi `amazon.nova-*` (tham số `AllowedModelPattern`). Cấu hình đổi được, nhưng quyền thì không.

❓ Đề hỏi "đảm bảo ứng dụng chỉ gọi được các model đã được phê duyệt" — bạn chọn IAM hay kiểm tra trong code? Vì sao?

### Bước 7 – Đọc log có cấu trúc
Console **CloudWatch → Logs Insights**, chọn log group `/aipc01/genai-api`, chạy:
```
fields @timestamp, modelId, latencyMs, usage.inputTokens, usage.outputTokens
| filter ispresent(modelId)
| stats count(*) as calls, avg(latencyMs) as avgMs, sum(usage.outputTokens) as outTokens by modelId
```
Lambda in ra mỗi request một dòng JSON nên Logs Insights tự nhận diện field.

❓ So sánh latency trung bình Nova Lite và Nova Pro. Đổi lấy chất lượng cao hơn thì tốn thêm bao nhiêu?

## Thử thách mở rộng
- Thay `InstantStrategy` bằng chiến lược canary (vd. predefined `AppConfig.Canary10Percent20Minutes`) và gắn CloudWatch alarm vào Environment (`Monitors`) để tự rollback.
- HTTP API không stream được response. Thêm Lambda Function URL với response streaming để trả token dần (Task 2.4.2).
- Thay quick-create bằng `AWS::ApiGatewayV2::Stage` riêng có `DefaultRouteSettings` (ThrottlingRateLimit/BurstLimit). Muốn quota theo từng khách hàng thì cần REST API + usage plan + API key.
- Chuyển `systemPrompt` sang Bedrock Prompt Management (Lab 04); AppConfig chỉ giữ prompt ARN + version.
- Chạy `cfn-lint` trên template trong một CodeBuild project, mở đầu cho CI/CD (Task 2.3.5).

## Góc đề thi
- **"Switch between foundation models without code changes or redeployment"** → AWS AppConfig (hosted configuration + deployment strategy, có validator và rollback). Biến môi trường Lambda không có validator, không triển khai dần và mỗi lần đổi là một lần cập nhật function.
- **"Generation takes longer than the API timeout"** → streaming response, hoặc xử lý bất đồng bộ (SQS + polling/callback, Step Functions). Không thể kéo dài integration timeout của HTTP API quá 30 giây; bước 1 đã cho thấy vì sao Lambda đặt 29 giây.
- **"Restrict which models an application can invoke"** → IAM policy giới hạn `Resource` theo ARN của foundation model **và** inference profile (cross-Region inference cần cả hai). Bước 6 đã cho thấy cấu hình sai không vượt qua được IAM.
- **"Intermittent ThrottlingException during spikes"** → SDK retry với exponential backoff + jitter (`mode: adaptive` trong code Lambda), trả 429 cho client, đệm bằng SQS nếu không cần đồng bộ.
- **"Prevent invalid configuration from reaching production"** → AppConfig validator (JSON Schema hoặc Lambda validator) + deployment strategy + CloudWatch alarm rollback.

## Dọn dẹp ⚠️
```bash
python labs/11-serverless-api-appconfig/cleanup.py
```
Script xoá trước các hosted configuration version do `switch_model.py` tạo (CloudFormation không quản lý chúng), sau đó xoá stack `aipc01-genai-api`. Nếu xoá stack thất bại vì deletion protection của AppConfig (environment/profile vừa được đọc cấu hình gần đây — kiểm tra docs), chạy lại với `--force` hoặc đợi hết thời gian bảo vệ.

Ở trạng thái nghỉ, Lambda và HTTP API không tính tiền, nhưng vẫn nên xoá để tài khoản gọn. Kiểm tra lại bằng `bash labs/tools/check_costly_resources.sh`.
