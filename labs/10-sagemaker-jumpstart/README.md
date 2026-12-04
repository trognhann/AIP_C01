# Lab 10 – SageMaker JumpStart (tuỳ chọn)

| Tuần | Thời gian | Chi phí ước tính | Hạ tầng |
|---|---|---|---|
| 6 | ~45–60 phút (chờ endpoint khởi tạo 5–15 phút) | Instance GPU nhỏ thường ~$1+/giờ (kiểm tra SageMaker pricing). Xoá ngay sau lab → dưới $1 | Console SageMaker AI (Studio + JumpStart) · real-time endpoint |

> ⚠️ Lab này **tốn tiền theo giờ** dù bạn không gửi request nào. Nếu không muốn trả phí: xem video, làm Bước 0 + đọc Bước 3–4 (duyệt JumpStart catalog và Model Registry miễn phí), bỏ qua phần deploy.

**Exam tasks:** 1.2.4, 2.2.1, 2.2.2, 2.2.3, 4.1.3, 4.2.5

**Học trước:**
- Khoá Udemy: Section 6 – "Intro to Amazon SageMaker AI", "Data Processing, Training, and Deployment with SageMaker", "SageMaker Deployment Safeguards", "Optimizing Foundation Model Deployments", "SageMaker Model Registry", "Hands On: SageMaker JumpStart"
- roadmap.sh: [Self-Hosted AI Models](https://roadmap.sh/ai-engineer/self-hosted-models@_qqITQ8O0Q0RWUeZsUXnY) · [Pre-trained Models](https://roadmap.sh/ai-engineer/pre-trained-models@d7fzv_ft12EopsQdmEsel) · [Inference](https://roadmap.sh/ai-engineer/inference@4NtUD9V64gkp8SFudj_ai) · [Hugging Face Models](https://roadmap.sh/ai-engineer/hugging-face-models@EIDbwbdolR_qsNKVDla6V) · [Open vs Closed Source Models](https://roadmap.sh/ai-engineer/closed-vs-open-source-models@RBwGsq9DngUsl8PrrCbqx) · [Auto-Scaling](https://roadmap.sh/aws/auto-scaling@dOAZG-NbjWiVdPKYEhWxj)

## Mục tiêu
- Tự deploy một model open-weight từ **SageMaker JumpStart** lên **real-time endpoint** và gọi thử.
- Thấy những gì được tạo ra phía sau (model → endpoint config → endpoint, có thể có inference component) và vì sao nó tính tiền theo giờ.
- Nối với kiến thức thi: khi nào chọn SageMaker thay vì Bedrock, các kiểu endpoint, auto scaling, deployment guardrails, Model Registry.
- Tập thói quen **dọn endpoint** ngay sau khi dùng.

## Chuẩn bị
- Đã có SageMaker AI domain (Studio). Nếu chưa, console SageMaker AI → *Set up for single user* (quick setup). Domain tạo thêm volume lưu trữ nhỏ (có phí lưu trữ nhỏ) — xoá domain khi không dùng nữa nếu muốn.
- **Quota**: tài khoản mới thường có quota 0 cho instance GPU dùng cho endpoint (vd. `ml.g5.xlarge for endpoint usage`). Kiểm tra *Service Quotas → Amazon SageMaker* và xin tăng trước vài ngày nếu cần (kiểm tra docs).
- Script hỗ trợ: `labs/10-sagemaker-jumpstart/endpoints.py` (liệt kê và xoá endpoint có xác nhận).

## Các bước

### Bước 0 – Kiểm tra hiện trạng (miễn phí)
```bash
python labs/10-sagemaker-jumpstart/endpoints.py
```
Nên thấy "Không có SageMaker endpoint nào". Ghi nhớ lệnh này — bạn sẽ chạy lại ở cuối.

❓ Endpoint SageMaker tính tiền theo gì? So với Bedrock on-demand tính tiền theo gì?

### Bước 1 – Chọn và deploy model trong JumpStart (console)
1. SageMaker AI console → **Studio** → mở Studio → **JumpStart**.
2. Chọn một model **nhỏ** (vd. model text-generation hoặc text-embedding cỡ nhỏ). Mở model card và xem: license, instance type hỗ trợ, sample payload.
3. **Deploy**: chọn instance type **nhỏ nhất** model hỗ trợ, số instance = 1, đặt tên endpoint bắt đầu bằng `aipc01-` (vd. `aipc01-jumpstart-demo`) để script nhận ra.
4. Chờ trạng thái **Creating → InService** (5–15 phút).

Trong lúc chờ, chạy lại `endpoints.py`: endpoint đang `Creating`, instance type, có inference component hay không.

❓ Tại sao một endpoint "đang rảnh" vẫn tốn tiền? Kiểu endpoint nào có thể scale về 0 khi không có request?

### Bước 2 – Gọi endpoint
- Cách dễ nhất: tab **Test inference** của endpoint trong Studio, dùng sample payload ở model card.
- Hoặc AWS CLI (payload theo định dạng model card hướng dẫn; endpoint dùng inference component cần thêm `--inference-component-name`, kiểm tra docs):
  ```bash
  aws sagemaker-runtime invoke-endpoint \
    --endpoint-name aipc01-jumpstart-demo \
    --content-type application/json \
    --cli-binary-format raw-in-base64-out \
    --body '{"inputs": "What is Retrieval-Augmented Generation?"}' \
    out.json && cat out.json
  ```

❓ So với `bedrock-runtime converse`: bạn phải tự lo những gì (định dạng payload riêng từng model, chọn instance, scale, vá container)? Bù lại bạn được gì?

### Bước 3 – Quan sát vận hành (console, chỉ đọc)
- Endpoint → **Monitor / CloudWatch**: `Invocations`, `ModelLatency`, `CPUUtilization`/`GPUUtilization`.
- Endpoint → **Auto scaling** (chỉ xem, không cần bật): target tracking theo `InvocationsPerInstance`.
- Đọc phần **deployment guardrails** khi cập nhật endpoint: blue/green với all-at-once / canary / linear, auto-rollback theo CloudWatch alarm.

❓ Model mới deploy có latency cao bất thường. Bạn muốn chuyển 10% traffic sang model mới trước, tự quay lại nếu alarm kêu. Cấu hình nào?

### Bước 4 – Model Registry (console, chỉ đọc)
Studio → **Models → Registered models**: model package group, version, **approval status** (PendingManualApproval / Approved / Rejected). Trong MLOps, chuyển trạng thái sang *Approved* có thể kích hoạt pipeline CI/CD deploy model.

❓ Đội của bạn fine-tune model mỗi tháng. Làm sao để biết endpoint production đang chạy version nào và quay lại version trước khi cần?

### Bước 5 – Xoá endpoint ⚠️
```bash
python labs/10-sagemaker-jumpstart/endpoints.py --delete aipc01-jumpstart-demo
python labs/10-sagemaker-jumpstart/endpoints.py
```
Script hỏi bạn gõ lại tên endpoint, rồi xoá theo thứ tự: inference components → endpoint → endpoint config → model.

## Thử thách mở rộng
1. Tìm trong JumpStart một model hỗ trợ **serverless inference** hoặc **asynchronous inference** (scale về 0) và đọc giới hạn của từng loại (kiểm tra docs).
2. Tìm hiểu Bedrock **Custom Model Import** và **Bedrock Marketplace**: khi nào chúng thay thế được việc tự deploy trên SageMaker?
3. Tính nhanh: endpoint GPU chạy 24/7 trong một tháng tốn bao nhiêu? Bao nhiêu request/tháng thì nó rẻ hơn Bedrock on-demand cho cùng tác vụ?

## Góc đề thi

| Lựa chọn | Khi nào |
|---|---|
| Amazon Bedrock (on-demand) | Model có sẵn trong Bedrock, không muốn quản hạ tầng, tải thất thường |
| SageMaker real-time endpoint | Model open-weight/fine-tuned riêng, cần chọn GPU, latency thấp, toàn quyền container |
| SageMaker serverless inference | Tải gián đoạn, chấp nhận cold start, không cần GPU |
| SageMaker asynchronous inference | Payload lớn, xử lý lâu, scale về 0 khi không có việc |
| SageMaker batch transform | Suy luận offline cho cả dataset |

- *Công ty fine-tune model open-weight bằng LoRA và cần host với version, phê duyệt và rollback* → **SageMaker Model Registry** + endpoint với **deployment guardrails** (blue/green, canary, auto-rollback) (Task 1.2.4).
- *Cần model cho tác vụ hẹp, rẻ và nhanh hơn model lớn* → model nhỏ chuyên biệt (JumpStart/Bedrock), hoặc model cascading (Task 2.2.3).
- *Endpoint quá tải giờ cao điểm, rảnh ban đêm* → **auto scaling** theo `InvocationsPerInstance` (Task 4.1.3, 4.2.5).
- *Nhiều model nhỏ, mỗi model ít traffic, muốn dùng chung hạ tầng GPU* → nhiều model trên một endpoint (**inference components** / multi-model endpoint) (Task 2.2.2).

## Dọn dẹp ⚠️
1. `python labs/10-sagemaker-jumpstart/endpoints.py --delete <endpoint-name>` cho **mọi** endpoint `aipc01-*`.
2. Chạy lại `python labs/10-sagemaker-jumpstart/endpoints.py` → phải thấy "Không có SageMaker endpoint nào".
3. Trong Studio: dừng các app/space đang chạy (JupyterLab, Code Editor) — chúng cũng tính tiền theo giờ.
4. Không dùng Studio nữa? Có thể xoá SageMaker domain (xoá hết user profile/space trước, kiểm tra docs).
5. `bash labs/tools/check_costly_resources.sh` để kiểm tra lần cuối.
