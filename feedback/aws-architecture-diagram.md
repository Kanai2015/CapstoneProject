# PDF Splitter Service - AWS Architecture Diagram

```mermaid
graph TB
    %% User and Frontend
    User[👤 User/Browser] --> CF[☁️ CloudFront Distribution]
    CF --> S3Dashboard[📦 S3 Bucket<br/>Dashboard Hosting<br/>Static Website]
    
    %% API Layer
    User --> APIGW[🚪 API Gateway<br/>POST /upload<br/>GET /metadata<br/>CORS Enabled]
    
    %% Lambda Functions
    APIGW --> UploadLambda[⚡ Upload Lambda<br/>Python 3.11<br/>256MB, 10s timeout]
    
    %% Storage Layer
    UploadLambda --> S3Uploads[📦 S3 Uploads Bucket<br/>Original PDFs<br/>Encryption Enabled]
    UploadLambda --> DDB[🗄️ DynamoDB Table<br/>Partition Key: processing_id<br/>Metadata Storage]
    
    %% Processing Flow
    S3Uploads -->|S3 Event Trigger| ProcessingLambda[⚡ Processing Lambda<br/>Python 3.11<br/>1024MB, 60s timeout]
    ProcessingLambda --> S3Outputs[📦 S3 Outputs Bucket<br/>Split PDF Files<br/>Encryption Enabled]
    ProcessingLambda --> DDB
    
    %% Monitoring
    UploadLambda --> CWLogs1[📊 CloudWatch Logs<br/>Upload Lambda]
    ProcessingLambda --> CWLogs2[📊 CloudWatch Logs<br/>Processing Lambda]
    
    %% IAM Roles
    IAMUpload[🔐 IAM Role - Upload Lambda<br/>• S3 read/write (uploads)<br/>• DynamoDB read/write<br/>• CloudWatch Logs] -.-> UploadLambda
    IAMProcessing[🔐 IAM Role - Processing Lambda<br/>• S3 read (uploads)<br/>• S3 write (outputs)<br/>• DynamoDB write<br/>• CloudWatch Logs] -.-> ProcessingLambda
    
    %% Data Flow Annotations
    classDef userFlow fill:#e1f5fe
    classDef apiFlow fill:#f3e5f5
    classDef storageFlow fill:#e8f5e8
    classDef processingFlow fill:#fff3e0
    classDef monitoringFlow fill:#fce4ec
    classDef securityFlow fill:#f1f8e9
    
    class User,CF,S3Dashboard userFlow
    class APIGW,UploadLambda apiFlow
    class S3Uploads,S3Outputs,DDB storageFlow
    class ProcessingLambda processingFlow
    class CWLogs1,CWLogs2 monitoringFlow
    class IAMUpload,IAMProcessing securityFlow
```

## Data Flow Description

### Upload Flow
1. **User** uploads PDF through **CloudFront** → **Dashboard** → **API Gateway** → **Upload Lambda**
2. **Upload Lambda** validates and stores PDF in **S3 Uploads Bucket**
3. **Upload Lambda** creates initial metadata record in **DynamoDB** (status: processing)

### Processing Flow
4. **S3 upload event** triggers **Processing Lambda**
5. **Processing Lambda** reads PDF from **S3 Uploads Bucket**
6. **Processing Lambda** detects blank pages and splits PDF
7. **Processing Lambda** stores output PDFs in **S3 Outputs Bucket**
8. **Processing Lambda** updates metadata in **DynamoDB** (status: completed/failed)

### Monitoring & Query Flow
9. Both **Lambda functions** log to **CloudWatch Logs**
10. **Dashboard** queries metadata via **API Gateway** → **Upload Lambda** → **DynamoDB**

## Security Features
- **IAM Roles** with least privilege access for both Lambda functions
- **S3 Buckets** have encryption enabled
- **API Gateway** has CORS enabled for web dashboard access
- **CloudWatch Logs** for audit trail and debugging

## Component Specifications
- **Upload Lambda**: Python 3.11, 256MB memory, 10s timeout
- **Processing Lambda**: Python 3.11, 1024MB memory, 60s timeout
- **DynamoDB**: Partition key `processing_id` for metadata storage
- **S3 Buckets**: Separate buckets for uploads and outputs with encryption