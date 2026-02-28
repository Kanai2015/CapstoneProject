import React from 'react';
import { MetadataRecord } from '../types';
import { formatFileSize, formatTimestamp, formatStatus } from '../utils/formatters';
import { sortMetadataByTimestamp } from '../utils/sorting';
import './MetadataTable.css';

interface MetadataTableProps {
  metadata: MetadataRecord[];
  loading: boolean;
}

const MetadataTable: React.FC<MetadataTableProps> = ({ metadata, loading }) => {
  // Sort metadata by timestamp (newest first)
  const sortedMetadata = sortMetadataByTimestamp(metadata);

  if (loading) {
    return (
      <div className="metadata-table-container">
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Loading metadata...</p>
        </div>
      </div>
    );
  }

  if (sortedMetadata.length === 0) {
    return (
      <div className="metadata-table-container">
        <div className="empty-state">
          <p className="empty-icon">📋</p>
          <p className="empty-text">No processed files yet</p>
          <p className="empty-hint">Upload a PDF file to get started</p>
        </div>
      </div>
    );
  }

  return (
    <div className="metadata-table-container">
      <table className="metadata-table">
        <thead>
          <tr>
            <th>Filename</th>
            <th>File Size</th>
            <th>Processing Time</th>
            <th>Output Count</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {sortedMetadata.map((record) => (
            <tr key={record.processing_id}>
              <td className="filename-cell" title={record.original_filename}>
                {record.original_filename}
              </td>
              <td>{formatFileSize(record.file_size_bytes)}</td>
              <td>{formatTimestamp(record.processing_timestamp)}</td>
              <td className="output-count-cell">{record.output_count}</td>
              <td>
                <span className={`status-badge status-${record.status}`}>
                  {formatStatus(record.status)}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default MetadataTable;
