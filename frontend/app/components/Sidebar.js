"use client";

import { useState } from "react";

const NAV_ITEMS = [
  { label: "Dashboard", icon: "📊", section: "main", id: "dashboard" },
  { label: "Activities", icon: "🏃", section: "main", id: "activities" },
  { label: "Sleep", icon: "😴", section: "main", id: "sleep" },
  { label: "Heart Rate / HRV", icon: "💓", section: "main", id: "hrv" },
  { label: "Nutrition", icon: "🥗", section: "main", id: "nutrition" },
  { label: "Body Metrics", icon: "⚖️", section: "main", id: "body" },
  { label: "Import Data", icon: "📥", section: "data", id: "import" },
  { label: "Connectors", icon: "🔗", section: "data", id: "connectors" },
  { label: "Settings", icon: "⚙️", section: "system", id: "settings" },
];

export default function Sidebar({ activePage, onNavigate, isOpen, onClose }) {
  const mainItems = NAV_ITEMS.filter((i) => i.section === "main");
  const dataItems = NAV_ITEMS.filter((i) => i.section === "data");
  const systemItems = NAV_ITEMS.filter((i) => i.section === "system");

  return (
    <>
      {/* Mobile overlay */}
      <div
        className={`sidebar-overlay ${isOpen ? "open" : ""}`}
        onClick={onClose}
      />

      <aside className={`sidebar ${isOpen ? "open" : ""}`}>
        {/* Brand */}
        <div className="sidebar-brand">
          <div className="sidebar-brand-icon">IC</div>
          <div>
            <h1>ImmuCore</h1>
            <span>v0.1.0</span>
          </div>
        </div>

        {/* Navigation */}
        <nav className="sidebar-nav">
          <div className="sidebar-section-label">Overview</div>
          {mainItems.map((item) => (
            <button
              key={item.id}
              className={`sidebar-link ${activePage === item.id ? "active" : ""}`}
              onClick={() => {
                onNavigate(item.id);
                onClose();
              }}
            >
              <span className="sidebar-link-icon">{item.icon}</span>
              {item.label}
            </button>
          ))}

          <div className="sidebar-section-label">Data</div>
          {dataItems.map((item) => (
            <button
              key={item.id}
              className={`sidebar-link ${activePage === item.id ? "active" : ""}`}
              onClick={() => {
                onNavigate(item.id);
                onClose();
              }}
            >
              <span className="sidebar-link-icon">{item.icon}</span>
              {item.label}
            </button>
          ))}

          <div className="sidebar-section-label">System</div>
          {systemItems.map((item) => (
            <button
              key={item.id}
              className={`sidebar-link ${activePage === item.id ? "active" : ""}`}
              onClick={() => {
                onNavigate(item.id);
                onClose();
              }}
            >
              <span className="sidebar-link-icon">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>

        {/* Footer */}
        <div className="sidebar-footer">
          <div className="sidebar-link" style={{ cursor: "default" }}>
            <span className="sidebar-link-icon">🔒</span>
            <span style={{ fontSize: "12px", color: "var(--text-muted)" }}>
              Local-first · Your data stays on your machine
            </span>
          </div>
        </div>
      </aside>
    </>
  );
}
