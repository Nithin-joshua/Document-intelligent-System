import React, { useState, useEffect } from "react";
import { Document, AuditLog } from "../types/document";
import { approveDocument, rejectDocument, updateDocumentFields, getAuditLogs } from "../services/api";
import StatusBadge from "./StatusBadge";

type Props = {
  document: Document;
  onClose: () => void;
  onRefresh: () => void;
};

export default function DocumentDetailsModal({ document: initialDoc, onClose, onRefresh }: Props) {
  const [doc, setDoc] = useState<Document>(initialDoc);
  const [extractedData, setExtractedData] = useState<Record<string, any>>(initialDoc.extracted_json || {});
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [saving, setSaving] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchLogs();
  }, [doc.id]);

  const fetchLogs = async () => {
    try {
      const logs = await getAuditLogs(doc.id);
      setAuditLogs(logs);
    } catch (err) {
      console.error("Failed to load audit logs", err);
    }
  };

  const handleFieldChange = (key: string, value: any) => {
    setExtractedData({
      ...extractedData,
      [key]: value,
    });
  };

  const handleSaveChanges = async () => {
    setSaving(true);
    setError(null);
    try {
      // Re-run validation rules on save if they exist
      const validationRules = doc.document_type?.validation_rules || {};
      const errorsList: any[] = [];
      const required = validationRules.required || [];
      required.forEach((field: string) => {
        if (!extractedData[field] || String(extractedData[field]).trim() === "") {
          errorsList.push({ field, message: `Required field '${field}' is missing.` });
        }
      });

      const updatedValResults = {
        passed: errorsList.length === 0,
        errors: errorsList,
      };

      const updatedDoc = await updateDocumentFields(doc.id, extractedData, updatedValResults);
      setDoc(updatedDoc);
      onRefresh();
      fetchLogs();
    } catch (err: any) {
      console.error(err);
      setError(err.response?.data?.detail || "Failed to update fields.");
    } finally {
      setSaving(false);
    }
  };

  const handleApprove = async () => {
    setActionLoading(true);
    setError(null);
    try {
      const updatedDoc = await approveDocument(doc.id);
      setDoc(updatedDoc);
      onRefresh();
      fetchLogs();
    } catch (err: any) {
      console.error(err);
      setError(err.response?.data?.detail || "Approval failed.");
    } finally {
      setActionLoading(false);
    }
  };

  const handleReject = async () => {
    setActionLoading(true);
    setError(null);
    try {
      const updatedDoc = await rejectDocument(doc.id);
      setDoc(updatedDoc);
      onRefresh();
      fetchLogs();
    } catch (err: any) {
      console.error(err);
      setError(err.response?.data?.detail || "Rejection failed.");
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl w-full max-w-6xl shadow-2xl flex flex-col max-h-[90vh] overflow-hidden">
        
        {/* Modal Header */}
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-slate-800 flex items-center space-x-3">
              <span>{doc.filename}</span>
              <StatusBadge status={doc.status} />
              <span className="text-xs text-slate-400 font-medium px-2 py-0.5 bg-slate-100 rounded-md">
                {doc.document_type?.name || "Unclassified"}
              </span>
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-full hover:bg-slate-100 text-slate-400 hover:text-slate-600 transition-colors"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Modal Body */}
        <div className="flex-1 overflow-y-auto p-6 grid grid-cols-1 lg:grid-cols-2 gap-6">
          
          {/* Left Pane - Raw OCR Text */}
          <div className="flex flex-col h-full bg-slate-50 border border-slate-200 rounded-xl p-4">
            <h3 className="text-sm font-semibold text-slate-700 uppercase tracking-wider mb-2 flex items-center justify-between">
              <span>Raw OCR Text Output</span>
              <span className="text-xs font-normal text-slate-500 lowercase bg-slate-200/50 px-2 py-0.5 rounded-md">
                read-only view
              </span>
            </h3>
            <pre className="flex-1 whitespace-pre-wrap font-mono text-xs text-slate-800 leading-relaxed bg-white border border-slate-100 p-4 rounded-lg overflow-y-auto max-h-[400px]">
              {doc.raw_ocr_text || "No OCR output extracted for this document."}
            </pre>
          </div>

          {/* Right Pane - Extracted Fields & Val Results */}
          <div className="flex flex-col h-full space-y-6">
            
            {/* Extracted Fields Form */}
            <div className="bg-white border border-slate-200 rounded-xl p-4">
              <h3 className="text-sm font-semibold text-slate-700 uppercase tracking-wider mb-3">
                Extracted Fields
              </h3>
              
              <div className="space-y-4 max-h-[350px] overflow-y-auto pr-1">
                {Object.keys(extractedData).length === 0 ? (
                  <p className="text-slate-500 text-sm">No structured data extracted.</p>
                ) : (
                  Object.entries(extractedData).map(([key, val]) => {
                    const conf = doc.confidence_json?.[key];
                    const confPercentage = conf ? Math.round(conf * 100) : null;
                    const isList = Array.isArray(val);
                    
                    return (
                      <div key={key} className="space-y-1">
                        <label className="flex justify-between text-xs font-semibold text-slate-500 capitalize">
                          <span>{key.replace(/_/g, " ")}</span>
                          {confPercentage !== null && (
                            <span className={confPercentage >= 80 ? "text-emerald-600" : confPercentage >= 60 ? "text-amber-600" : "text-rose-600"}>
                              {confPercentage}% confidence
                            </span>
                          )}
                        </label>
                        
                        {isList ? (
                          <input
                            type="text"
                            value={val.join(", ")}
                            onChange={(e) => handleFieldChange(key, e.target.value.split(",").map(s => s.trim()))}
                            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none"
                          />
                        ) : (
                          <input
                            type="text"
                            value={val ?? ""}
                            onChange={(e) => handleFieldChange(key, e.target.value)}
                            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none"
                          />
                        )}
                      </div>
                    );
                  })
                )}
              </div>

              <div className="mt-4 flex justify-end">
                <button
                  onClick={handleSaveChanges}
                  disabled={saving}
                  className="px-4 py-2 bg-indigo-600 text-white hover:bg-indigo-700 disabled:bg-indigo-300 font-semibold text-sm rounded-lg transition-colors shadow-sm"
                >
                  {saving ? "Saving..." : "Save changes"}
                </button>
              </div>
            </div>

            {/* Validation Errors */}
            {doc.validation_results?.errors && doc.validation_results.errors.length > 0 && (
              <div className="bg-rose-50 border border-rose-200 rounded-xl p-4">
                <h4 className="text-sm font-semibold text-rose-800 mb-2">
                  Validation Warnings
                </h4>
                <ul className="list-disc pl-5 text-rose-700 text-xs space-y-1">
                  {doc.validation_results.errors.map((err, idx) => (
                    <li key={idx}>{err.message}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>

        {/* Audit Log timeline panel */}
        {auditLogs.length > 0 && (
          <div className="px-6 py-4 bg-slate-50 border-t border-slate-100 max-h-[180px] overflow-y-auto">
            <h4 className="text-xs font-semibold text-slate-600 uppercase tracking-wider mb-2">
              Chronological Audit Trail
            </h4>
            <div className="space-y-2 text-xs">
              {auditLogs.map((log) => (
                <div key={log.id} className="flex justify-between items-center text-slate-600 border-b border-slate-200/50 pb-1">
                  <div className="flex items-center space-x-2">
                    <span className="font-semibold text-slate-800 uppercase text-[10px] bg-slate-200 px-1.5 py-0.5 rounded">
                      {log.action}
                    </span>
                    <span>by <strong>{log.performed_by}</strong></span>
                    {log.status_after && (
                      <span className="text-slate-400">
                        ({log.status_before || "start"} &rarr; {log.status_after})
                      </span>
                    )}
                  </div>
                  <span className="text-slate-400">{new Date(log.timestamp).toLocaleString()}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Modal Footer */}
        <div className="px-6 py-4 border-t border-slate-100 bg-white flex items-center justify-between">
          <div className="text-xs text-slate-500">
            Average confidence: <strong className="text-slate-700">{Math.round((doc.confidence_score || 0) * 100)}%</strong>
          </div>
          
          <div className="flex items-center space-x-3">
            {error && <span className="text-xs text-rose-600 mr-2 font-medium">{error}</span>}
            
            <button
              onClick={handleReject}
              disabled={actionLoading}
              className="px-4 py-2 border border-slate-300 text-slate-700 hover:bg-slate-50 font-semibold text-sm rounded-lg transition-colors"
            >
              Reject
            </button>
            <button
              onClick={handleApprove}
              disabled={actionLoading}
              className="px-5 py-2 bg-emerald-600 text-white hover:bg-emerald-700 font-semibold text-sm rounded-lg transition-colors shadow-sm"
            >
              Approve Document
            </button>
          </div>
        </div>

      </div>
    </div>
  );
}
