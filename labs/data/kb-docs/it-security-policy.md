# AnyCompany IT Security Policy (2026)

Owner: Information Security · Effective: January 1, 2026 · Supersedes: IT Security Policy 2024

## 1. Accounts and passwords

Passwords must be at least 14 characters long. Multi-factor authentication (MFA) is mandatory for email, VPN, and every AWS account. Passwords must never be shared, including with IT staff.

## 2. Devices

Company laptops must have full-disk encryption enabled (FileVault on macOS, BitLocker on Windows). Screens must lock automatically after 5 minutes of inactivity. Lost or stolen devices must be reported to the IT Service Desk within 1 hour.

## 3. Phishing

Report suspected phishing emails to security@anycompany.example within 1 hour of receipt by using the "Report Phishing" button. Do not forward the email to colleagues.

## 4. Data classification

AnyCompany uses four data classification levels: Public, Internal, Confidential, and Restricted. Restricted data, such as customer payment data and health data, must never leave the production AWS accounts and must be encrypted with customer managed AWS KMS keys.

## 5. Generative AI usage

Employees must not paste Confidential or Restricted data into personal or third-party AI tools. The approved generative AI assistant is AnyChat, which runs on Amazon Bedrock inside AnyCompany's AWS accounts. AnyChat has Amazon Bedrock Guardrails enabled with PII masking. Prompts and responses in AnyChat are logged for 90 days for security auditing.

## 6. Access reviews

Managers review their team's access to production systems every quarter. Access that is no longer needed must be removed within 5 business days of the review.
