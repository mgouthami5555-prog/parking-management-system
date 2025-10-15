"use client";
import { useEffect, useState } from "react";

function useAuthFetch() {
  return async (url: string, init?: RequestInit) => {
    const token = typeof window !== 'undefined' ? localStorage.getItem("token") : null;
    return fetch(url, {
      ...(init || {}),
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers || {}),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
    });
  };
}

export default function DashboardPage() {
  const [summary, setSummary] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const authFetch = useAuthFetch();

  useEffect(() => {
    (async() => {
      try {
        const res = await authFetch(process.env.NEXT_PUBLIC_API_BASE + "/reports/summary");
        if (res.status === 401) {
          window.location.href = "/login";
          return;
        }
        const data = await res.json();
        setSummary(data);
      } catch (e: any) {
        setError(e.message);
      }
    })();
  }, []);

  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-semibold">Dashboard</h1>
      {error && <p className="text-red-600 text-sm">{error}</p>}
      {!summary ? (
        <p>Loading...</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 border rounded">
            <div className="text-sm text-gray-500">Today's Bookings</div>
            <div className="text-2xl font-bold">{summary.todays_bookings}</div>
          </div>
          <div className="p-4 border rounded">
            <div className="text-sm text-gray-500">Revenue Paid Total</div>
            <div className="text-2xl font-bold">${summary.revenue_paid_total?.toFixed(2)}</div>
          </div>
          <div className="p-4 border rounded">
            <div className="text-sm text-gray-500">Total Slots</div>
            <div className="text-2xl font-bold">{summary.total_slots}</div>
          </div>
        </div>
      )}
    </div>
  );
}
