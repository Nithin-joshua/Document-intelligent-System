import axios from "axios";
import { Document, DocumentType, DashboardStats, AuditLog } from "../types/document";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Documents API Actions
export const getDocuments = async (status?: string, documentTypeId?: number): Promise<Document[]> => {
  const params: Record<string, any> = {};
  if (status) params.status = status;
  if (documentTypeId) params.document_type_id = documentTypeId;
  
  const response = await api.get<Document[]>("/documents", { params });
  return response.data;
};

export const getDocumentDetails = async (id: number): Promise<Document> => {
  const response = await api.get<Document>(`/documents/${id}`);
  return response.data;
};

export const uploadDocument = async (file: File): Promise<any> => {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post("/documents/upload", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return response.data;
};

export const updateDocumentFields = async (
  id: number,
  extracted_json: Record<string, any>,
  validation_results?: any
): Promise<Document> => {
  const response = await api.put<Document>(`/documents/${id}`, {
    extracted_json,
    validation_results,
  });
  return response.data;
};

export const approveDocument = async (id: number): Promise<Document> => {
  const response = await api.post<Document>(`/documents/${id}/approve`);
  return response.data;
};

export const rejectDocument = async (id: number): Promise<Document> => {
  const response = await api.post<Document>(`/documents/${id}/reject`);
  return response.data;
};

export const getDashboardStats = async (): Promise<DashboardStats> => {
  const response = await api.get<DashboardStats>("/documents/statistics");
  return response.data;
};

// Document Types API Configuration Actions
export const getDocumentTypes = async (): Promise<DocumentType[]> => {
  const response = await api.get<DocumentType[]>("/document-types/");
  return response.data;
};

export const createDocumentType = async (
  docType: Omit<DocumentType, "id">
): Promise<DocumentType> => {
  const response = await api.post<DocumentType>("/document-types/", docType);
  return response.data;
};

export const updateDocumentType = async (
  id: number,
  docType: Partial<DocumentType>
): Promise<DocumentType> => {
  const response = await api.put<DocumentType>(`/document-types/${id}`, docType);
  return response.data;
};

export const deleteDocumentType = async (id: number): Promise<void> => {
  await api.delete(`/document-types/${id}`);
};

// Audit Logs
export const getAuditLogs = async (documentId?: number): Promise<AuditLog[]> => {
  const url = documentId ? `/audit-logs/document/${documentId}` : "/audit-logs/";
  const response = await api.get<AuditLog[]>(url);
  return response.data;
};

export default api;
