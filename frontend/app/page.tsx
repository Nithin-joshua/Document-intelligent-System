"use client";

import { useEffect, useState } from "react";
import DocumentTable from "../components/DocumentTable";
import DashboardStats from "../components/DashboardStats";
import DocumentUpload from "../components/DocumentUpload";
import DocumentDetailsModal from "../components/DocumentDetailsModal";
import { getDocuments, getDashboardStats, getDocumentTypes } from "../services/api";
import { Document, DocumentType, DashboardStats as StatsType } from "../types/document";

const TEXTS = {
  title: "AI Document Intelligence Platform",
  subtitle: "Enterprise Intelligent Document Ingestion & Extraction Platform",
  refreshButton: "Refresh Data",
  loadingMessage: "Loading platform dashboard...",
  errorPrefix: "Error: ",
  tryAgainButton: "Try Again",
};

export default function Home() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [documentTypes, setDocumentTypes] = useState<DocumentType[]>([]);
  const [stats, setStats] = useState<StatsType | null>(null);
  
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const [activeTab, setActiveTab] = useState("documents");
  const [selectedDoc, setSelectedDoc] = useState<Document | null>(null);
  const [selectedTypeFilter, setSelectedTypeFilter] = useState<number | undefined>(undefined);
  const [selectedStatusFilter, setSelectedStatusFilter] = useState<string | undefined>(undefined);

  const fetchAllData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [docsData, statsData, typesData] = await Promise.all([
        getDocuments(selectedStatusFilter, selectedTypeFilter),
        getDashboardStats(),
        getDocumentTypes(),
      ]);
      setDocuments(docsData);
      setStats(statsData);
      setDocumentTypes(typesData);
    } catch (err: any) {
      console.error("Failed to fetch dashboard data:", err);
      setError(err.message || "Failed to load data. Ensure backend is running.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAllData();
  }, [selectedTypeFilter, selectedStatusFilter]);

  return (
    <main className="min-h-screen bg-slate-50/50 py-8 px-4 sm:px-6 lg:px-8 font-sans">
      <div className="max-w-7xl mx-auto space-y-6">
        
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-200 pb-4">
          <div>
            <h1 className="text-2xl font-extrabold text-slate-800 tracking-tight">
              {TEXTS.title}
            </h1>
            <p className="text-slate-500 text-sm mt-1">
              {TEXTS.subtitle}
            </p>
          </div>
          
          <button
            onClick={fetchAllData}
            disabled={loading}
            className="inline-flex items-center justify-center px-4 py-2 text-sm font-semibold text-white bg-indigo-600 hover:bg-indigo-500 rounded-lg shadow-sm transition-colors disabled:opacity-50"
          >
            {TEXTS.refreshButton}
          </button>
        </div>

        {/* Dashboard Stats */}
        <DashboardStats stats={stats} loading={loading && !stats} />

        {/* Filters & Tabs Navigation */}
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center border-b border-slate-200 gap-4 pb-2">
          <div className="flex space-x-6">
            <button
              onClick={() => setActiveTab("documents")}
              className={`pb-3 font-semibold text-sm border-b-2 transition-all ${
                activeTab === "documents"
                  ? "border-indigo-600 text-indigo-600"
                  : "border-transparent text-slate-500 hover:text-slate-700"
              }`}
            >
              Documents List
            </button>
            <button
              onClick={() => setActiveTab("upload")}
              className={`pb-3 font-semibold text-sm border-b-2 transition-all ${
                activeTab === "upload"
                  ? "border-indigo-600 text-indigo-600"
                  : "border-transparent text-slate-500 hover:text-slate-700"
              }`}
            >
              Upload Center
            </button>
            <button
              onClick={() => setActiveTab("types")}
              className={`pb-3 font-semibold text-sm border-b-2 transition-all ${
                activeTab === "types"
                  ? "border-indigo-600 text-indigo-600"
                  : "border-transparent text-slate-500 hover:text-slate-700"
              }`}
            >
              Extraction Profiles
            </button>
          </div>

          {activeTab === "documents" && (
            <div className="flex items-center space-x-3 w-full sm:w-auto">
              <select
                value={selectedTypeFilter || ""}
                onChange={(e) => setSelectedTypeFilter(e.target.value ? Number(e.target.value) : undefined)}
                className="bg-white border border-slate-300 text-slate-700 text-xs font-semibold rounded-lg px-3 py-1.5 focus:border-indigo-500 outline-none cursor-pointer"
              >
                <option value="">All Document Types</option>
                {documentTypes.map(t => (
                  <option key={t.id} value={t.id}>{t.name}</option>
                ))}
              </select>

              <select
                value={selectedStatusFilter || ""}
                onChange={(e) => setSelectedStatusFilter(e.target.value || undefined)}
                className="bg-white border border-slate-300 text-slate-700 text-xs font-semibold rounded-lg px-3 py-1.5 focus:border-indigo-500 outline-none cursor-pointer"
              >
                <option value="">All Statuses</option>
                <option value="uploaded">Uploaded</option>
                <option value="processing">Processing</option>
                <option value="validation_passed">Validation Passed</option>
                <option value="validation_failed">Validation Failed</option>
                <option value="pending_review">Pending Review</option>
                <option value="approved">Approved</option>
                <option value="rejected">Rejected</option>
              </select>
            </div>
          )}
        </div>

        {/* Content Panels */}
        {loading && documents.length === 0 && (
          <div className="flex justify-center items-center py-12">
            <p className="text-slate-500 font-medium text-sm">{TEXTS.loadingMessage}</p>
          </div>
        )}

        {error && !loading && (
          <div className="bg-rose-50 border border-rose-200 p-4 rounded-xl shadow-sm my-4">
            <div className="flex justify-between items-center">
              <p className="text-sm font-semibold text-rose-800">
                {TEXTS.errorPrefix} {error}
              </p>
              <button
                onClick={fetchAllData}
                className="text-xs font-bold text-rose-700 hover:text-rose-500 underline ml-4"
              >
                {TEXTS.tryAgainButton}
              </button>
            </div>
          </div>
        )}

        {!error && activeTab === "documents" && (
          <DocumentTable
            documents={documents}
            onSelectDocument={(doc) => setSelectedDoc(doc)}
          />
        )}

        {!error && activeTab === "upload" && (
          <DocumentUpload onUploadSuccess={fetchAllData} />
        )}

        {!error && activeTab === "types" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {documentTypes.map((t) => (
              <div key={t.id} className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-bold text-slate-800">{t.name}</h3>
                  <span className="text-[10px] font-bold text-indigo-700 bg-indigo-50 border border-indigo-100 px-2 py-0.5 uppercase rounded-md">
                    code: {t.code}
                  </span>
                </div>
                <p className="text-sm text-slate-500 leading-relaxed">{t.description || "No description configured."}</p>
                
                <div className="space-y-2">
                  <span className="text-xs font-bold text-slate-400 uppercase tracking-wider block">Prompt Template Instructions</span>
                  <pre className="text-[11px] font-mono text-slate-700 bg-slate-50 border border-slate-100 rounded-lg p-3 overflow-x-auto whitespace-pre-wrap max-h-[150px]">
                    {t.prompt_template}
                  </pre>
                </div>

                {t.validation_rules?.required && (
                  <div className="space-y-1">
                    <span className="text-xs font-bold text-slate-400 uppercase tracking-wider block">Required fields checklist</span>
                    <div className="flex flex-wrap gap-2">
                      {t.validation_rules.required.map((field) => (
                        <span key={field} className="text-xs font-medium text-slate-600 bg-slate-100 border border-slate-200 px-2 py-0.5 rounded">
                          {field}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Selected Document Details Drawer Modal */}
        {selectedDoc && (
          <DocumentDetailsModal
            document={selectedDoc}
            onClose={() => setSelectedDoc(null)}
            onRefresh={fetchAllData}
          />
        )}
      </div>
    </main>
  );
}
