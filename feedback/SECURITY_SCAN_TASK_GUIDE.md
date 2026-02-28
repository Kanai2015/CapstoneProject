# Security Scan Task Guide - Findings Only

## Overview

Task 18 has been added to the PDF Splitter Service implementation plan to perform comprehensive security scanning and vulnerability assessment of the application code and infrastructure.

**IMPORTANT**: This task is for **FINDINGS ONLY**. Do not apply any fixes, update packages, or modify code. The goal is to identify and document all security issues for review and prioritization.

## Task Location

**Task Number**: 18 (Security scanning and vulnerability assessment - findings only)
**File**: `.kiro/specs/pdf-splitter-service/tasks.md`
**Position**: Between Task 17 (Integration testing) and Task 19 (Final checkpoint)

## Key Principle: Findings Only - No Fixes

⚠️ **CRITICAL**: During this security scan:
- ✅ DO: Run scans, identify issues, document findings
- ❌ DO NOT: Apply fixes, update packages, modify code
- ❌ DO NOT: Run `npm audit fix` or similar auto-fix commands
- ❌ DO NOT: Update dependencies or change configurations
- ✅ DO: Provide recommendations for remediation in the report

## Task Structure

⚠️ **FINDINGS ONLY - NO FIXES ALLOWED** ⚠️

This security scan is designed to identify and document security issues WITHOUT applying any fixes. The purpose is to:
1. Get a complete picture of the security posture
2. Allow stakeholders to review and prioritize findings
3. Plan remediation efforts separately
4. Avoid unintended consequences from hasty fixes

**What You WILL Do**:
- Run security scanning tools
- Document all findings with full details
- Categorize findings by severity
- Provide remediation recommendations
- Create comprehensive security report

**What You WILL NOT Do**:
- Apply any fixes or patches
- Update any dependencies or packages
- Modify any code or configuration files
- Run auto-fix commands (npm audit fix, etc.)
- Make any changes to infrastructure

The security scan task consists of 10 sub-tasks covering different aspects of security:

### 18.1 Python Lambda Dependencies Scan
**Tools**: `pip-audit` or `safety`
**Target**: 
- `lambda/upload/requirements.txt`
- `lambda/processing/requirements.txt`

**Purpose**: Identify known vulnerabilities in Python dependencies

**Commands**:
```bash
# Install pip-audit
pip install pip-audit

# Scan upload Lambda (DO NOT USE --fix flag)
cd lambda/upload
pip-audit -r requirements.txt

# Scan processing Lambda (DO NOT USE --fix flag)
cd lambda/processing
pip-audit -r requirements.txt
```

**What to Document**:
- Package name and version
- Vulnerability ID (CVE number)
- Severity level
- Description of vulnerability
- Recommended fix version (but DO NOT apply it)

### 18.2 Node.js Dashboard Dependencies Scan
**Tools**: `npm audit`
**Target**: `dashboard/package.json`

**Purpose**: Identify known vulnerabilities in Node.js dependencies

**Commands**:
```bash
cd dashboard
npm audit
# DO NOT run: npm audit fix
```

**What to Document**:
- Package name and version
- Vulnerability severity
- Description of vulnerability
- Recommended fix version (but DO NOT apply it)
- Dependency path (direct vs transitive)

### 18.3 Terraform Infrastructure Code Scan
**Tools**: `tfsec`
**Target**: `infrastructure/terraform/`

**Purpose**: Identify security misconfigurations in infrastructure code

**Installation & Usage**:
```bash
# Install tfsec (Windows)
choco install tfsec

# Or download from: https://github.com/aquasecurity/tfsec/releases

# Run scan (DO NOT modify any .tf files)
cd infrastructure/terraform
tfsec .
```

**What to Document**:
- Rule ID and description
- Severity level
- File and line number
- Current configuration
- Recommended secure configuration (but DO NOT apply it)

**Common Issues to Look For**:
- Unencrypted S3 buckets
- Public S3 bucket access
- Overly permissive IAM policies
- Missing encryption for DynamoDB
- Insecure API Gateway configuration

### 18.4 Python Static Code Analysis
**Tools**: `bandit`
**Target**: 
- `lambda/upload/handler.py`
- `lambda/processing/handler.py`

**Purpose**: Identify security issues in Python code

**Commands**:
```bash
# Install bandit
pip install bandit

# Scan upload Lambda (DO NOT modify code)
bandit -r lambda/upload/handler.py

# Scan processing Lambda (DO NOT modify code)
bandit -r lambda/processing/handler.py
```

**What to Document**:
- Issue ID and description
- Severity and confidence level
- File and line number
- Code snippet showing the issue
- Recommended fix (but DO NOT apply it)

**Common Issues to Look For**:
- Hardcoded secrets or credentials
- SQL injection vulnerabilities
- Command injection risks
- Insecure deserialization
- Weak cryptography

### 18.5 TypeScript Static Code Analysis
**Tools**: `eslint` with security plugins
**Target**: `dashboard/src/`

**Purpose**: Identify security issues in TypeScript/React code

**Setup**:
```bash
cd dashboard
npm install --save-dev eslint-plugin-security
```

**Configuration** (add to `.eslintrc.json`):
```json
{
  "plugins": ["security"],
  "extends": ["plugin:security/recommended"]
}
```

**Commands**:
```bash
# Run linter (DO NOT modify code)
npm run lint
```

**What to Document**:
- Rule ID and description
- Severity level
- File and line number
- Code snippet showing the issue
- Recommended fix (but DO NOT apply it)

**Common Issues to Look For**:
- XSS vulnerabilities
- Insecure random number generation
- Unsafe regular expressions
- Insecure localStorage usage

### 18.6 IAM Permissions Review
**Tools**: Manual review + AWS CLI
**Target**: IAM roles and policies

**Purpose**: Ensure least privilege access

**Review Checklist** (Document findings, DO NOT modify):
- [ ] Upload Lambda has only necessary S3 permissions (uploads bucket)
- [ ] Processing Lambda has only necessary S3 permissions (both buckets)
- [ ] No wildcard permissions (s3:*, dynamodb:*)
- [ ] S3 buckets have public access blocked
- [ ] CloudFront OAI is properly configured
- [ ] No overly broad resource ARNs

**Commands**:
```bash
# List IAM roles (DO NOT modify)
aws iam list-roles --query "Roles[?contains(RoleName, 'pdf-splitter')]"

# Get role policy (DO NOT modify)
aws iam get-role-policy --role-name <role-name> --policy-name <policy-name>

# Check S3 bucket public access (DO NOT modify)
aws s3api get-public-access-block --bucket pdf-splitter-service-dev-uploads
```

**What to Document**:
- Role name and attached policies
- Overly permissive actions or resources
- Missing security controls
- Recommended least-privilege configuration (but DO NOT apply it)

### 18.7 Encryption Configuration Verification
**Tools**: AWS CLI + Terraform state
**Target**: All AWS resources

**Purpose**: Ensure data is encrypted at rest and in transit

**Verification Checklist** (Document findings, DO NOT modify):
- [ ] S3 buckets have encryption enabled (SSE-S3 or SSE-KMS)
- [ ] DynamoDB table has encryption enabled
- [ ] API Gateway uses HTTPS only
- [ ] CloudFront enforces HTTPS (redirect-to-https)
- [ ] Lambda environment variables are encrypted

**Commands**:
```bash
# Check S3 encryption (DO NOT modify)
aws s3api get-bucket-encryption --bucket pdf-splitter-service-dev-uploads

# Check DynamoDB encryption (DO NOT modify)
aws dynamodb describe-table --table-name pdf-splitter-service-metadata-dev

# Check CloudFront HTTPS (DO NOT modify)
aws cloudfront get-distribution --id <distribution-id>
```

**What to Document**:
- Resource name and type
- Current encryption status
- Missing encryption configurations
- Recommended encryption settings (but DO NOT apply them)

### 18.8 Input Validation Testing
**Tools**: Manual testing + automated scripts
**Target**: Upload endpoints and file processing

**Purpose**: Verify all inputs are properly validated

**Test Cases** (Document results, DO NOT modify code):
1. **Malicious Filenames**:
   - `../../../etc/passwd` (path traversal)
   - `<script>alert('xss')</script>.pdf` (XSS)
   - `file; rm -rf /.pdf` (command injection)

2. **File Type Bypass**:
   - Rename `.txt` file to `.pdf`
   - Upload file with PDF extension but wrong magic bytes
   - Upload executable disguised as PDF

3. **Oversized Files**:
   - Upload 6 MB file (should be rejected)
   - Upload exactly 5 MB file (should succeed)

4. **Malformed Requests**:
   - Missing required fields
   - Invalid JSON
   - SQL injection attempts in metadata

**What to Document**:
- Test case description
- Expected behavior
- Actual behavior
- Validation gaps identified
- Recommended validation improvements (but DO NOT implement them)

### 18.9 CORS and API Gateway Configuration Review
**Tools**: AWS CLI + browser DevTools
**Target**: API Gateway configuration

**Purpose**: Ensure secure API configuration

**Review Checklist** (Document findings, DO NOT modify):
- [ ] CORS configured with specific origins (not `*`)
- [ ] API Gateway throttling enabled
- [ ] Request validation enabled
- [ ] Access logs configured
- [ ] API keys or authentication configured (if required)

**Commands**:
```bash
# Get API Gateway configuration (DO NOT modify)
aws apigateway get-rest-api --rest-api-id <api-id>

# Check CORS configuration (DO NOT modify)
aws apigateway get-method --rest-api-id <api-id> --resource-id <resource-id> --http-method OPTIONS
```

**What to Document**:
- Current CORS configuration
- Throttling settings
- Validation rules
- Missing security controls
- Recommended secure configuration (but DO NOT apply it)

### 18.10 Security Scan Report
**Tools**: Document compilation
**Target**: All findings from sub-tasks 18.1-18.9

**Purpose**: Create comprehensive security assessment report

**Report Structure**:
```markdown
# Security Scan Report - PDF Splitter Service

## Executive Summary
- Scan date: [Date]
- Total findings: X
- Critical: X
- High: X
- Medium: X
- Low: X

## Findings by Category

### 1. Dependency Vulnerabilities
[List findings from 18.1 and 18.2]
- Finding ID
- Severity
- Description
- Affected component
- Recommendation (DO NOT include "Fixed" status)

### 2. Infrastructure Security
[List findings from 18.3]

### 3. Code Security
[List findings from 18.4 and 18.5]

### 4. Access Control
[List findings from 18.6]

### 5. Encryption
[List findings from 18.7]

### 6. Input Validation
[List findings from 18.8]

### 7. API Security
[List findings from 18.9]

## Detailed Findings

For each finding:
- **Finding ID**: [Unique identifier]
- **Severity**: [CRITICAL/HIGH/MEDIUM/LOW]
- **Category**: [Dependency/Infrastructure/Code/etc.]
- **Location**: [File/Resource name and line number]
- **Description**: [What is the issue]
- **Impact**: [What could happen if exploited]
- **Recommendation**: [How to fix - but NOT marked as fixed]
- **References**: [CVE numbers, documentation links]

## Prioritized Remediation Plan

### Priority 1: Critical Findings
[List all CRITICAL findings with recommendations]

### Priority 2: High Findings
[List all HIGH findings with recommendations]

### Priority 3: Medium Findings
[List all MEDIUM findings with recommendations]

### Priority 4: Low Findings
[List all LOW findings with recommendations]

## Recommendations for Ongoing Security

- Implement automated security scanning in CI/CD
- Schedule regular security assessments
- Keep dependencies up to date
- Monitor security advisories
- Implement security training for team

## Appendix

- Tool versions used
- Scan commands executed
- Raw scan outputs (attached separately)
```

**Important**: This report should contain ONLY findings and recommendations, NOT remediation actions taken.

## Tools Installation Guide

### Windows

```bash
# Python tools
pip install pip-audit safety bandit

# Node.js tools (already available)
npm install -g npm

# Terraform security scanner
choco install tfsec

# Or download from GitHub releases
```

### Linux/Mac

```bash
# Python tools
pip install pip-audit safety bandit

# Node.js tools (already available)
npm install -g npm

# Terraform security scanner
brew install tfsec
```

## Execution Order

Recommended order for executing security scan tasks:

1. **18.1** - Python dependencies (quick, automated)
2. **18.2** - Node.js dependencies (quick, automated)
3. **18.3** - Terraform scan (quick, automated)
4. **18.4** - Python static analysis (quick, automated)
5. **18.5** - TypeScript static analysis (quick, automated)
6. **18.7** - Encryption verification (medium, semi-automated)
7. **18.6** - IAM review (medium, manual)
8. **18.9** - CORS/API Gateway review (medium, manual)
9. **18.8** - Input validation testing (time-consuming, manual)
10. **18.10** - Compile report (final step)

## Expected Outcomes

### Clean Scan
If all scans pass with no findings:
- Document clean scan results
- Note scan date and tool versions
- Include evidence (screenshots, logs)
- Proceed to next task

### Findings Identified
If vulnerabilities are found:
1. Categorize by severity (CRITICAL/HIGH/MEDIUM/LOW)
2. Document each finding with full details
3. Provide remediation recommendations
4. **DO NOT apply any fixes**
5. **DO NOT update any packages or code**
6. Create comprehensive report for stakeholder review

### Critical or High Severity Findings
If CRITICAL or HIGH severity issues are found:
- Flag for immediate stakeholder attention
- Document potential business impact
- Provide prioritized remediation recommendations
- **DO NOT attempt to fix without approval**
- Schedule follow-up meeting to discuss remediation plan

## Integration with CI/CD

Consider automating these scans in CI/CD pipeline:

```yaml
# Example GitHub Actions workflow
name: Security Scan
on: [push, pull_request]

jobs:
  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Python dependency scan
        run: |
          pip install pip-audit
          pip-audit -r lambda/upload/requirements.txt
          pip-audit -r lambda/processing/requirements.txt
      
      - name: Node.js dependency scan
        run: |
          cd dashboard
          npm audit --audit-level=high
      
      - name: Terraform security scan
        run: |
          cd infrastructure/terraform
          tfsec .
      
      - name: Python static analysis
        run: |
          pip install bandit
          bandit -r lambda/
```

## References

- **pip-audit**: https://github.com/pypa/pip-audit
- **safety**: https://github.com/pyupio/safety
- **bandit**: https://github.com/PyCQA/bandit
- **tfsec**: https://github.com/aquasecurity/tfsec
- **npm audit**: https://docs.npmjs.com/cli/v8/commands/npm-audit
- **eslint-plugin-security**: https://github.com/eslint-community/eslint-plugin-security

## Related Documentation

- Security guidelines: `.kiro/steering/security.md`
- Task list: `.kiro/specs/pdf-splitter-service/tasks.md`
- Requirements: `.kiro/specs/pdf-splitter-service/requirements.md`

---

**Created**: February 5, 2026
**Task**: 18 - Security scanning and vulnerability assessment
**Status**: Ready for execution
