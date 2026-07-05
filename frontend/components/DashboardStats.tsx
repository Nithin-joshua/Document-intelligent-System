import { DashboardStats as StatsType } from "../types/document";

type Props = {
  stats: StatsType | null;
  loading: boolean;
};

export default function DashboardStats({ stats, loading }: Props) {
  if (loading || !stats) {
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {[1, 2, 3, 4].map((index) => (
          <div
            key={index}
            className="bg-white border border-slate-100 rounded-xl p-6 shadow-sm animate-pulse"
          >
            <div className="flex justify-between items-start">
              <div className="space-y-3 w-2/3">
                <div className="h-4 bg-slate-200 rounded w-3/4"></div>
                <div className="h-8 bg-slate-200 rounded w-1/2"></div>
                <div className="h-3 bg-slate-200 rounded w-5/6"></div>
              </div>
              <div className="h-12 w-12 rounded-lg bg-slate-200"></div>
            </div>
          </div>
        ))}
      </div>
    );
  }

  const confidencePercentage = Math.round(stats.average_confidence * 100);

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      
      {/* Total Documents */}
      <div className="relative group overflow-hidden bg-white hover:bg-gradient-to-br hover:from-white hover:to-indigo-50/20 border border-slate-100 rounded-xl p-6 shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1">
        <div className="flex justify-between items-start">
          <div className="space-y-2">
            <p className="text-xs font-bold text-slate-400 uppercase tracking-wider">
              Total Documents
            </p>
            <h3 className="text-3xl font-extrabold text-slate-900 tracking-tight transition-colors group-hover:text-indigo-900">
              {stats.total_documents}
            </h3>
            <p className="text-xs text-indigo-600 font-semibold">
              Processed across all formats
            </p>
          </div>
          <div className="p-3 bg-indigo-50 text-indigo-600 rounded-lg group-hover:bg-indigo-100 group-hover:scale-110 transition-all duration-300">
            <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
        </div>
      </div>

      {/* Average Confidence */}
      <div className="relative group overflow-hidden bg-white hover:bg-gradient-to-br hover:from-white hover:to-emerald-50/20 border border-slate-100 rounded-xl p-6 shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1">
        <div className="flex justify-between items-start">
          <div className="space-y-2">
            <p className="text-xs font-bold text-slate-400 uppercase tracking-wider">
              Average Confidence
            </p>
            <h3 className="text-3xl font-extrabold text-slate-900 tracking-tight transition-colors group-hover:text-emerald-900">
              {confidencePercentage}%
            </h3>
            <p className="text-xs text-emerald-600 font-semibold">
              Extraction reliability
            </p>
          </div>
          <div className="p-3 bg-emerald-50 text-emerald-600 rounded-lg group-hover:bg-emerald-100 group-hover:scale-110 transition-all duration-300">
            <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
        </div>
      </div>

      {/* Review Queue */}
      <div className="relative group overflow-hidden bg-white hover:bg-gradient-to-br hover:from-white hover:to-amber-50/20 border border-slate-100 rounded-xl p-6 shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1">
        <div className="flex justify-between items-start">
          <div className="space-y-2">
            <p className="text-xs font-bold text-slate-400 uppercase tracking-wider">
              Review Queue
            </p>
            <h3 className="text-3xl font-extrabold text-slate-900 tracking-tight transition-colors group-hover:text-amber-900">
              {stats.review_queue_count}
            </h3>
            <p className="text-xs text-amber-600 font-semibold">
              Awaiting verification
            </p>
          </div>
          <div className="p-3 bg-amber-50 text-amber-600 rounded-lg group-hover:bg-amber-100 group-hover:scale-110 transition-all duration-300">
            <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
            </svg>
          </div>
        </div>
      </div>

      {/* Rejected Documents */}
      <div className="relative group overflow-hidden bg-white hover:bg-gradient-to-br hover:from-white hover:to-rose-50/20 border border-slate-100 rounded-xl p-6 shadow-sm hover:shadow-md transition-all duration-300 hover:-translate-y-1">
        <div className="flex justify-between items-start">
          <div className="space-y-2">
            <p className="text-xs font-bold text-slate-400 uppercase tracking-wider">
              Rejected Documents
            </p>
            <h3 className="text-3xl font-extrabold text-slate-900 tracking-tight transition-colors group-hover:text-rose-900">
              {stats.rejected_count}
            </h3>
            <p className="text-xs text-rose-600 font-semibold">
              Flagged processing failures
            </p>
          </div>
          <div className="p-3 bg-rose-50 text-rose-600 rounded-lg group-hover:bg-rose-100 group-hover:scale-110 transition-all duration-300">
            <svg className="w-6 h-6" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
        </div>
      </div>

    </div>
  );
}
