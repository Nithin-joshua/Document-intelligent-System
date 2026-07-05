export interface DocumentType {
  id: number;
  name: string;
  code: string;
  description?: string;
  prompt_template: string;
  schema_json?: any;
  validation_rules?: {
    required?: string[];
    patterns?: Record<string, string>;
    bounds?: Record<string, { min?: number; max?: number }>;
  };
}

export type DocumentWorkflowStatus =
  | "uploaded"
  | "processing"
  | "validation_passed"
  | "validation_failed"
  | "pending_review"
  | "approved"
  | "rejected";

export interface Document {
  id: number;
  filename: string;
  document_type_id?: number;
  status: DocumentWorkflowStatus;
  confidence_score?: number;
  raw_ocr_text?: string;
  extracted_json?: Record<string, any>;
  confidence_json?: Record<string, number>;
  validation_results?: {
    passed: boolean;
    errors: Array<{ field: string; message: string }>;
  };
  source_type: string;
  processed_at?: string;
  created_at: string;
  updated_at: string;
  document_type?: DocumentType;
}

export interface AuditLog {
  id: number;
  document_id?: number;
  action: string;
  status_before?: string;
  status_after?: string;
  performed_by: string;
  details?: any;
  timestamp: string;
}

export interface DashboardStats {
  total_documents: number;
  status_distribution: Record<string, number>;
  document_type_distribution: Record<string, number>;
  average_confidence: number;
  review_queue_count: number;
  rejected_count: number;
}
