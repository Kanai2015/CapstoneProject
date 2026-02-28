# Product Overview for PDF splitter service

## PDF Splitter Service

A serverless application that automatically processes PDF documents containing multiple invoices by splitting them at blank page boundaries.

## Core Functionality

- Upload PDF documents via web dashboard
- Automatically detect blank pages as split boundaries
- Split PDFs into separate output files
- Track processing status and metadata
- Download individual split PDFs

## Key Components

1. **Upload Lambda** - Validates PDFs, stores to S3, creates metadata records
2. **Processing Lambda** - Splits PDFs at blank pages, stores outputs
3. **Storage Layer** - S3 buckets (uploads/outputs) and DynamoDB for metadata
4. **React Dashboard** - Web UI for uploads and monitoring (S3 + CloudFront)

## Target Users

Developers and operations teams managing invoice processing workflows that need automated PDF splitting based on blank page boundaries.
