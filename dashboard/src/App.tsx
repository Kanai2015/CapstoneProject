import React, { useState, useEffect } from 'react';
import FileUpload from './components/FileUpload';
import MetadataTable from './components/MetadataTable';
import { fetchMetadata } from './api/client';
import { MetadataRecord } from './types';

// API endpoint - can be configured via environment variable
const API_ENDPOINT = import.meta.env.VITE_API_ENDPOINT || 'http://localhost:4000';

const App: React.FC = () => {
  const [metadata, setMetadata] = useState<MetadataRecord[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch metadata from API
  const loadMetadata = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const data = await fetchMetadata(API_ENDPOINT);
      setMetadata(data);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to load metadata';
      setError(errorMessage);
      console.error('Error fetching metadata:', err);
    } finally {
      setLoading(false);
    }
  };

  // Fetch metadata on component mount
  useEffect(() => {
    loadMetadata();
  }, []);

  // Handle successful upload - refresh metadata
  const handleUploadSuccess = () => {
    loadMetadata();
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>PDF Splitter Dashboard</h1>
        <p className="app-description">
          Upload PDF documents to automatically split them at blank page boundaries
        </p>
      </header>

      <main className="app-main">
        <section className="upload-section">
          <h2>Upload PDF</h2>
          <FileUpload 
            onUploadSuccess={handleUploadSuccess} 
            apiEndpoint={API_ENDPOINT} 
          />
        </section>

        <section className="metadata-section">
          <h2>Processing History</h2>
          {error && (
            <div className="error-message" role="alert">
              <p>⚠️ {error}</p>
              <button onClick={loadMetadata} className="retry-button">
                Retry
              </button>
            </div>
          )}
          <MetadataTable metadata={metadata} loading={loading} />
        </section>
      </main>
    </div>
  );
};

export default App;
