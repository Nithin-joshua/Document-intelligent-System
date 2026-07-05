import React from "react";

type HeaderProps = {
  role: "Admin" | "Reviewer" | "Approver";
  setRole: (role: "Admin" | "Reviewer" | "Approver") => void;
  onRefresh: () => void;
  loading: boolean;
};

export default function Header({ role, setRole, onRefresh, loading }: HeaderProps) {
  return (
    <header className="h-16 bg-white border-b border-gray-200 flex items-center justify-between px-8 shadow-sm z-10 sticky top-0">
      {/* Left side: Global Search Placeholder */}
      <div className="flex-1 max-w-md hidden md:flex">
        <div className="relative w-full">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <svg className="h-4 w-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>
          <input
            type="text"
            placeholder="Search across platform..."
            className="block w-full pl-10 pr-3 py-2 border border-gray-200 rounded-lg leading-5 bg-gray-50 placeholder-gray-400 focus:outline-none focus:bg-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm transition-colors"
          />
        </div>
      </div>

      {/* Right side: Actions & Profile */}
      <div className="flex items-center space-x-6 ml-auto">
        {/* Refresh Button */}
        <button
          onClick={onRefresh}
          disabled={loading}
          className="text-gray-500 hover:text-indigo-600 transition-colors p-2 rounded-full hover:bg-indigo-50 disabled:opacity-50"
          title="Refresh Data"
        >
          <svg className={`w-5 h-5 ${loading ? "animate-spin" : ""}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
        </button>

        {/* Notifications */}
        <button className="relative text-gray-500 hover:text-indigo-600 transition-colors p-2 rounded-full hover:bg-indigo-50">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
          </svg>
          <span className="absolute top-1 right-1 block h-2 w-2 rounded-full bg-red-500 ring-2 ring-white"></span>
        </button>

        {/* Divider */}
        <div className="h-6 border-l border-gray-200"></div>

        {/* Role Selector mimicking Profile */}
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-700 font-bold text-sm shrink-0">
            {role.charAt(0)}
          </div>
          <div className="flex flex-col">
            <span className="text-xs font-semibold text-gray-900 leading-tight">View As Role</span>
            <select
              value={role}
              onChange={(e) => setRole(e.target.value as "Admin" | "Reviewer" | "Approver")}
              className="text-sm font-medium text-indigo-600 bg-transparent border-none p-0 cursor-pointer focus:outline-none focus:ring-0 w-auto"
              style={{ appearance: 'none' }}
            >
              <option value="Admin">Administrator</option>
              <option value="Reviewer">AP Reviewer</option>
              <option value="Approver">Finance Approver</option>
            </select>
          </div>
          <svg className="w-4 h-4 text-gray-400 pointer-events-none" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </div>
      </div>
    </header>
  );
}
