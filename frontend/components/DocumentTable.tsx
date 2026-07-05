import { Document } from "../types/document";
import StatusBadge from "./StatusBadge";

type Props = {
  documents: Document[];
  onSelectDocument: (doc: Document) => void;
};

export default function DocumentTable({ documents, onSelectDocument }: Props) {
  if (documents.length === 0) {
    return (
      <div className="text-center py-12 bg-white border rounded-xl shadow-sm">
        <p className="text-slate-500 text-sm font-medium">No documents processed yet.</p>
      </div>
    );
  }

  return (
    <div className="bg-white border border-slate-200 rounded-xl overflow-hidden shadow-sm">
      <table className="min-w-full divide-y divide-slate-200 text-left">
        <thead className="bg-slate-50">
          <tr>
            <th className="px-6 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Filename
            </th>
            <th className="px-6 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Type
            </th>
            <th className="px-6 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Processed At
            </th>
            <th className="px-6 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Status
            </th>
            <th className="px-6 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Confidence
            </th>
            <th className="relative px-6 py-3.5">
              <span className="sr-only">Actions</span>
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-200 bg-white">
          {documents.map((doc) => {
            const confidencePercentage = Math.round((doc.confidence_score || 0) * 100);
            
            return (
              <tr
                key={doc.id}
                className="hover:bg-slate-50 cursor-pointer transition-colors"
                onClick={() => onSelectDocument(doc)}
              >
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-slate-800">
                  {doc.filename}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-600 font-medium">
                  {doc.document_type?.name || "Unclassified"}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-500">
                  {doc.processed_at
                    ? new Date(doc.processed_at).toLocaleString()
                    : new Date(doc.created_at).toLocaleString()}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  <StatusBadge status={doc.status} />
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm">
                  <div className="flex items-center space-x-2">
                    <div className="w-16 bg-slate-200 rounded-full h-1.5 overflow-hidden">
                      <div
                        className={`h-full rounded-full ${
                          confidencePercentage >= 80
                            ? "bg-emerald-500"
                            : confidencePercentage >= 60
                            ? "bg-amber-500"
                            : "bg-rose-500"
                        }`}
                        style={{ width: `${confidencePercentage}%` }}
                      />
                    </div>
                    <span className="font-semibold text-slate-700 text-xs">
                      {confidencePercentage}%
                    </span>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onSelectDocument(doc);
                    }}
                    className="text-indigo-600 hover:text-indigo-900 font-semibold focus:outline-none"
                  >
                    View details
                  </button>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
