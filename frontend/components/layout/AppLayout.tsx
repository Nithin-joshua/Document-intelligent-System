import React from "react";
import Sidebar from "./Sidebar";
import Header from "./Header";

type AppLayoutProps = {
  children: React.ReactNode;
  activeTab: string;
  setActiveTab: (tab: string) => void;
  allowedTabs: string[];
  role: "Admin" | "Reviewer" | "Approver";
  setRole: (role: "Admin" | "Reviewer" | "Approver") => void;
  onRefresh: () => void;
  loading: boolean;
};

export default function AppLayout({
  children,
  activeTab,
  setActiveTab,
  allowedTabs,
  role,
  setRole,
  onRefresh,
  loading,
}: AppLayoutProps) {
  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden font-sans">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} allowedTabs={allowedTabs} />
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header role={role} setRole={setRole} onRefresh={onRefresh} loading={loading} />
        <main className="flex-1 overflow-y-auto p-8 relative">
          <div className="max-w-7xl mx-auto space-y-6">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
}
