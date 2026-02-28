// Utility functions for sorting metadata records

import { MetadataRecord } from '../types';

/**
 * Sort metadata records by processing_timestamp in descending order (newest first)
 * @param records - Array of metadata records
 * @returns Sorted array with newest records first
 */
export const sortMetadataByTimestamp = (records: MetadataRecord[]): MetadataRecord[] => {
  return [...records].sort((a, b) => {
    const dateA = new Date(a.processing_timestamp).getTime();
    const dateB = new Date(b.processing_timestamp).getTime();
    return dateB - dateA; // Descending order (newest first)
  });
};
