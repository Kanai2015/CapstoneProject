import { MetadataRecord, UploadResponse, ErrorResponse } from '../types';

/**
 * Upload a PDF file to the API
 * @param file - The PDF file to upload
 * @param apiUrl - The base API URL
 * @returns Promise resolving to UploadResponse with processing_id
 * @throws Error with message from API or network error
 */
export async function uploadPDF(file: File, apiUrl: string): Promise<UploadResponse> {
  try {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${apiUrl}/upload`, {
      method: 'POST',
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      // API returned an error response
      const errorData = data as ErrorResponse;
      throw new Error(errorData.error || `Upload failed with status ${response.status}`);
    }

    return data as UploadResponse;
  } catch (error) {
    // Handle network errors or JSON parsing errors
    if (error instanceof Error) {
      throw error;
    }
    throw new Error('Failed to upload PDF: Unknown error');
  }
}

/**
 * Fetch all metadata records from the API
 * @param apiUrl - The base API URL
 * @returns Promise resolving to array of MetadataRecord
 * @throws Error with message from API or network error
 */
export async function fetchMetadata(apiUrl: string): Promise<MetadataRecord[]> {
  try {
    const response = await fetch(`${apiUrl}/metadata`, {
      method: 'GET',
    });

    const data = await response.json();

    if (!response.ok) {
      // API returned an error response
      const errorData = data as ErrorResponse;
      throw new Error(errorData.error || `Failed to fetch metadata with status ${response.status}`);
    }

    // API returns {items: MetadataRecord[]}
    return data.items as MetadataRecord[];
  } catch (error) {
    // Handle network errors or JSON parsing errors
    if (error instanceof Error) {
      throw error;
    }
    throw new Error('Failed to fetch metadata: Unknown error');
  }
}
