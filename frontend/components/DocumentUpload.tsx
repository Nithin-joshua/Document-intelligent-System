import React, { useState, useRef } from "react";
import { uploadDocument } from "../services/api";

type Props = {
  onUploadSuccess: () => void;
};

export default function DocumentUpload({ onUploadSuccess }: Props) {
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const processFile = async (file: File) => {
    setUploading(true);
    setError(null);
    setSuccessMsg(null);
    try {
      const response = await uploadDocument(file);
      setSuccessMsg(`Successfully classified as ${response.document_type} and processed!`);
      onUploadSuccess();
    } catch (err: any) {
      console.error(err);
      setError(err.response?.data?.detail || "Ingestion pipeline execution failed.");
    } finally {
      setUploading(false);
    }
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      await processFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      await processFile(e.target.files[0]);
    }
  };

  const onButtonClick = () => {
    inputRef.current?.click();
  };

  return (
    <div className="w-full max-w-xl mx-auto my-6">
      <form
        className={`relative p-8 border-2 border-dashed rounded-xl text-center transition-all ${
          dragActive
            ? "border-indigo-500 bg-indigo-50/50"
            : "border-slate-300 bg-white hover:border-slate-400"
        }`}
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        onSubmit={(e) => e.preventDefault()}
      >
        <input
          ref={inputRef}
          type="file"
          className="hidden"
          accept=".pdf,.png,.jpg,.jpeg,.tiff,.bmp"
          onChange={handleChange}
        />
        
        <div className="flex flex-col items-center justify-center space-y-3">
          <div className="p-4 bg-slate-50 rounded-full text-slate-400">
            <svg
              className="w-8 h-8"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth="2"
                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
              />
            </svg>
          </div>
          
          <h3 className="text-base font-semibold text-slate-700">
            Drag & drop files here, or{" "}
            <button
              type="button"
              className="text-indigo-600 hover:text-indigo-500 font-semibold focus:outline-none"
              onClick={onButtonClick}
            >
              browse
            </button>
          </h3>
          <p className="text-xs text-slate-500">
            Supports PDF, JPG, PNG, TIFF, BMP (up to 10MB)
          </p>
        </div>

        {uploading && (
          <div className="absolute inset-0 flex items-center justify-center bg-white/80 rounded-xl">
            <div className="flex items-center space-x-3 text-indigo-600">
              <svg className="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
              </svg>
              <span className="font-semibold text-sm">Classifying and extracting...</span>
            </div>
          </div>
        )}
      </form>

      {error && (
        <div className="mt-3 p-3 bg-rose-50 text-rose-800 text-sm rounded-lg border border-rose-200">
          {error}
        </div>
      )}

      {successMsg && (
        <div className="mt-3 p-3 bg-emerald-50 text-emerald-800 text-sm rounded-lg border border-emerald-200">
          {successMsg}
        </div>
      )}
    </div>
  );
}
