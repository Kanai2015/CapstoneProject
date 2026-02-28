// Type definitions for PDF Splitter Service

export interface MetadataRecord {
  processing_id: string;
  original_filename: string;
  file_size_bytes: number;
  processing_timestamp: string; // ISO 8601 format
  output_count: number;
  s3_upload_key: string;
  s3_output_prefix: string;
  status: 'processing' | 'completed' | 'failed';
}

export interface UploadResponse {
  processing_id: string;
  message: string;
}

export interface ErrorResponse {
  error: string;
  processing_id?: string;
}
