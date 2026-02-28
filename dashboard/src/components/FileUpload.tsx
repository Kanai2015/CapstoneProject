import React, { useState, useRef, DragEvent, ChangeEvent, useEffect } from 'react';
import { uploadPDF } from '../api/client';
import './FileUpload.css';

interface FileUploadProps {
  onUploadSuccess: () => void;
  apiEndpoint: string;
}

const FileUpload: React.FC<FileUploadProps> = ({ onUploadSuccess, apiEndpoint }) => {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [hasConsented, setHasConsented] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error' | null; text: string }>({
    type: null,
    text: '',
  });
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Load consent status from localStorage on mount
  useEffect(() => {
    const consentTimestamp = localStorage.getItem('pdf-splitter-consent-timestamp');
    if (consentTimestamp) {
      setHasConsented(true);
    }
  }, []);

  const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5 MB

  const handleConsentChange = (e: ChangeEvent<HTMLInputElement>) => {
    const isChecked = e.target.checked;
    setHasConsented(isChecked);
    
    if (isChecked) {
      // Store consent timestamp in localStorage
      const timestamp = new Date().toISOString();
      localStorage.setItem('pdf-splitter-consent-timestamp', timestamp);
    } else {
      // Remove consent if unchecked
      localStorage.removeItem('pdf-splitter-consent-timestamp');
    }
  };

  const validateFile = (file: File): string | null => {
    // Validate file type
    if (file.type !== 'application/pdf') {
      return 'Invalid file type. Please upload a PDF file.';
    }

    // Validate file size
    if (file.size > MAX_FILE_SIZE) {
      return 'File size exceeds 5 MB limit.';
    }

    return null;
  };

  const handleFileUpload = async (file: File) => {
    // Check consent before processing
    if (!hasConsented) {
      setMessage({ 
        type: 'error', 
        text: 'Please accept the Terms of Service and Privacy Policy before uploading.' 
      });
      return;
    }

    // Validate file
    const validationError = validateFile(file);
    if (validationError) {
      setMessage({ type: 'error', text: validationError });
      return;
    }

    // Clear previous messages
    setMessage({ type: null, text: '' });
    setIsUploading(true);

    try {
      const response = await uploadPDF(file, apiEndpoint);
      setMessage({
        type: 'success',
        text: `Upload successful! Processing ID: ${response.processing_id}`,
      });
      onUploadSuccess();
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Upload failed';
      setMessage({ type: 'error', text: errorMessage });
    } finally {
      setIsUploading(false);
    }
  };

  const handleDragEnter = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDragOver = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileUpload(files[0]);
    }
  };

  const handleFileInputChange = (e: ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      handleFileUpload(files[0]);
    }
  };

  const handleClickUpload = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="file-upload-container">
      {/* Data Handling Information */}
      <div className="data-handling-info">
        <h3>How We Handle Your Data</h3>
        <p>When you upload a PDF file:</p>
        <ul>
          <li>Your file is securely stored in encrypted cloud storage</li>
          <li>The file is automatically processed to detect and split at blank pages</li>
          <li>Split output files are stored separately for your access</li>
          <li>Metadata about your upload is tracked for processing history</li>
          <li>All data is encrypted in transit and at rest</li>
        </ul>
      </div>

      {/* Consent Checkbox */}
      <div className="consent-section">
        <label className="consent-label">
          <input
            type="checkbox"
            checked={hasConsented}
            onChange={handleConsentChange}
            className="consent-checkbox"
          />
          <span className="consent-text">
            I accept the{' '}
            <a 
              href="/terms-of-service.html" 
              target="_blank" 
              rel="noopener noreferrer"
              className="consent-link"
            >
              Terms of Service
            </a>
            {' '}and{' '}
            <a 
              href="/privacy-policy.html" 
              target="_blank" 
              rel="noopener noreferrer"
              className="consent-link"
            >
              Privacy Policy
            </a>
          </span>
        </label>
      </div>

      <div
        className={`file-upload-dropzone ${isDragging ? 'dragging' : ''} ${isUploading ? 'uploading' : ''} ${!hasConsented ? 'disabled' : ''}`}
        onDragEnter={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        onClick={hasConsented ? handleClickUpload : undefined}
        role="button"
        tabIndex={hasConsented ? 0 : -1}
        aria-label="Upload PDF file"
        aria-disabled={!hasConsented}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept="application/pdf,.pdf"
          onChange={handleFileInputChange}
          style={{ display: 'none' }}
          disabled={isUploading || !hasConsented}
        />
        
        {isUploading ? (
          <div className="upload-progress">
            <div className="spinner"></div>
            <p>Uploading...</p>
          </div>
        ) : (
          <div className="upload-prompt">
            <p className="upload-icon">📄</p>
            <p className="upload-text">
              {hasConsented 
                ? 'Drag and drop a PDF file here, or click to select'
                : 'Please accept the terms to enable upload'}
            </p>
            <p className="upload-hint">Maximum file size: 5 MB</p>
          </div>
        )}
      </div>

      {message.type && (
        <div className={`message ${message.type}`} role="alert">
          {message.text}
        </div>
      )}
    </div>
  );
};

export default FileUpload;
