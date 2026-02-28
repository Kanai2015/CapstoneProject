// Utility functions for formatting metadata display

/**
 * Format file size from bytes to human-readable format (KB/MB)
 * @param bytes - File size in bytes
 * @returns Formatted string with appropriate unit
 */
export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes';
  
  const kb = bytes / 1024;
  if (kb < 1024) {
    return `${kb.toFixed(2)} KB`;
  }
  
  const mb = kb / 1024;
  return `${mb.toFixed(2)} MB`;
};

/**
 * Format ISO 8601 timestamp to human-readable format
 * @param isoTimestamp - ISO 8601 formatted timestamp string
 * @returns Human-readable date and time string (e.g., "Jan 15, 2024 10:30 AM")
 */
export const formatTimestamp = (isoTimestamp: string): string => {
  const date = new Date(isoTimestamp);
  
  const options: Intl.DateTimeFormatOptions = {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
    hour12: true,
  };
  
  return date.toLocaleString('en-US', options);
};

/**
 * Format processing status for display
 * @param status - Processing status ('processing', 'completed', 'failed')
 * @returns Formatted status string with appropriate capitalization
 */
export const formatStatus = (status: 'processing' | 'completed' | 'failed'): string => {
  return status.charAt(0).toUpperCase() + status.slice(1);
};
