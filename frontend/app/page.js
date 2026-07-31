"use client";

import { useState } from "react";
import Sidebar from "./components/Sidebar";
import DashboardCards from "./components/DashboardCards";

export default function Home() {
  const [activePage, setActivePage] = useState("dashboard");
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const PAGE_TITLES = {
    dashboard: "Dashboard",
    activities: "Activities",
    sleep: "Sleep Analysis",
    hrv: "Heart Rate & HRV",
    nutrition: "Nutrition",
    body: "Body Metrics",
    import: "Import Data",
    connectors: "Connectors",
    settings: "Settings",
  };

  return (
    <div className="app-layout">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <main className="main-content">
        {/* Header */}
        <header className="main-header">
          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <button
              className="mobile-toggle"
              onClick={() => setSidebarOpen(!sidebarOpen)}
              aria-label="Toggle sidebar"
            >
              ☰
            </button>
            <h2>{PAGE_TITLES[activePage] || "Dashboard"}</h2>
          </div>

          <div className="header-actions">
            <div className="header-status">
              <div className="status-dot" />
              Local Mode
            </div>
          </div>
        </header>

        {/* Body */}
        <div className="main-body">
          {activePage === "dashboard" && <DashboardCards />}

          {activePage !== "dashboard" && (
            <div className="section">
              <div className="section-header">
                <h3 className="section-title">
                  {PAGE_TITLES[activePage]}
                </h3>
                <span className="badge badge-cyan">Coming in Week 2</span>
              </div>
              <p style={{ color: "var(--text-secondary)", fontSize: 14 }}>
                This view will display detailed{" "}
                {PAGE_TITLES[activePage]?.toLowerCase()} data once the Week 2
                query layer and analytics API are built. The data connectors
                are already ingesting data into the local SQLite database.
              </p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
