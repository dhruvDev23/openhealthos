"use client";

import { useState, useEffect } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/**
 * DashboardCards – fetches health data from the API and renders summary cards
 */
export default function DashboardCards() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch(`${API_BASE}/health`)
      .then((res) => res.json())
      .then(setHealth)
      .catch((err) => setError(err.message));
  }, []);

  const cards = [
    {
      label: "Sleep Quality",
      value: "7h 23m",
      change: "+12%",
      changeType: "positive",
      icon: "😴",
      iconColor: "purple",
    },
    {
      label: "Steps Today",
      value: "10,421",
      change: "+8%",
      changeType: "positive",
      icon: "🚶",
      iconColor: "green",
    },
    {
      label: "HRV (SDNN)",
      value: "52 ms",
      change: "-3%",
      changeType: "negative",
      icon: "💓",
      iconColor: "red",
    },
    {
      label: "Resting HR",
      value: "62 bpm",
      change: "Stable",
      changeType: "neutral",
      icon: "❤️",
      iconColor: "cyan",
    },
    {
      label: "VO₂ Max",
      value: "48.3",
      change: "+2%",
      changeType: "positive",
      icon: "🫁",
      iconColor: "green",
    },
    {
      label: "Active Calories",
      value: "487",
      change: "+15%",
      changeType: "positive",
      icon: "🔥",
      iconColor: "amber",
    },
  ];

  return (
    <>
      {/* API Status */}
      {error && (
        <div
          className="section"
          style={{ borderColor: "var(--accent-amber)", marginBottom: 24 }}
        >
          <p style={{ color: "var(--accent-amber)", fontSize: 14 }}>
            ⚠️ Backend API unreachable: {error}. Start it with{" "}
            <code style={{ fontFamily: "var(--font-mono)" }}>
              immucore start
            </code>
          </p>
        </div>
      )}

      {health && (
        <div
          className="section"
          style={{ borderColor: "var(--accent-green)", marginBottom: 24 }}
        >
          <p style={{ color: "var(--accent-green)", fontSize: 14 }}>
            ✅ API Connected — {health.app} is {health.status}
          </p>
        </div>
      )}

      {/* Metric cards */}
      <div className="dashboard-grid">
        {cards.map((card) => (
          <div className="card" key={card.label}>
            <div className="card-header">
              <span className="card-label">{card.label}</span>
              <div className={`card-icon ${card.iconColor}`}>{card.icon}</div>
            </div>
            <div className="card-value">{card.value}</div>
            <div className={`card-change ${card.changeType}`}>
              {card.change} vs last week
            </div>
          </div>
        ))}
      </div>

      {/* Data sources section */}
      <div className="section">
        <div className="section-header">
          <h3 className="section-title">Connected Sources</h3>
          <span className="badge badge-green">3 Active</span>
        </div>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(200px, 1fr))",
            gap: 12,
          }}
        >
          {[
            { name: "Apple Health", status: "Connected", icon: "🍎" },
            { name: "Garmin Connect", status: "Connected", icon: "⌚" },
            { name: "CSV Import", status: "Ready", icon: "📄" },
          ].map((src) => (
            <div
              key={src.name}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 12,
                padding: "12px 16px",
                background: "var(--bg-primary)",
                borderRadius: "var(--radius-sm)",
                border: "1px solid var(--border-subtle)",
              }}
            >
              <span style={{ fontSize: 24 }}>{src.icon}</span>
              <div>
                <div
                  style={{
                    fontSize: 14,
                    fontWeight: 600,
                    color: "var(--text-primary)",
                  }}
                >
                  {src.name}
                </div>
                <div
                  style={{
                    fontSize: 12,
                    color: "var(--accent-green)",
                  }}
                >
                  {src.status}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </>
  );
}
