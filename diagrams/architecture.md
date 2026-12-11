# Sơ đồ kiến trúc

## Tổng hợp mẫu và triển khai

```mermaid
flowchart LR
    Source["CDK TypeScript"] --> Synth["cdk synth"]
    Synth --> Templates["Hai mẫu CloudFormation JSON"]
    Templates --> Deploy["CloudFormation với LabRole"]
    Deploy --> Foundation["Stack nền (VPC, subnet và S3)"]
    Deploy --> Application["Stack ứng dụng (API, Lambda và DynamoDB)"]
    Foundation -->|VpcId, SubnetIds, RouteTableIds| Application
```

## Luồng ghi và đọc ghi chú

```mermaid
flowchart LR
    Client["Yêu cầu có chữ ký AWS IAM"] --> API["API Gateway"]
    subgraph VPC["VPC - hai subnet cô lập"]
        Lambda["Lambda"] --> Endpoint["Gateway endpoint"]
    end
    API --> Lambda
    Endpoint --> Dynamo["DynamoDB"]
    Lambda --> Logs["CloudWatch Logs"]
```

Bucket S3 thuộc stack nền và dùng để lưu tệp của đề tài. API dùng xác thực AWS IAM. Lambda gọi DynamoDB qua gateway endpoint. VPC không có NAT Gateway.

[Quay lại README](../README.md)
