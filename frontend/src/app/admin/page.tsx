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

export default function AdminPage() {
  const authFetch = useAuthFetch();
  const [locations, setLocations] = useState<any[]>([]);
  const [name, setName] = useState("");
  const [address, setAddress] = useState("");

  async function load() {
    const res = await authFetch(process.env.NEXT_PUBLIC_API_BASE + "/locations");
    if (res.status === 401) { window.location.href = "/(auth)/login"; return; }
    setLocations(await res.json());
  }

  useEffect(() => { load(); }, []);

  async function createLocation() {
    const res = await authFetch(process.env.NEXT_PUBLIC_API_BASE + "/locations", {
      method: "POST",
      body: JSON.stringify({ name, address }),
    });
    if (res.ok) { setName(""); setAddress(""); await load(); }
  }

  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-semibold">Admin</h1>
      <div className="border rounded p-4">
        <h2 className="font-medium mb-2">Create Location</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <input placeholder="Name" className="border rounded px-3 py-2" value={name} onChange={(e)=>setName(e.target.value)} />
          <input placeholder="Address" className="border rounded px-3 py-2" value={address} onChange={(e)=>setAddress(e.target.value)} />
        </div>
        <button className="mt-3 bg-blue-600 text-white px-4 py-2 rounded" onClick={createLocation}>Create</button>
      </div>
      <div className="border rounded p-4">
        <h2 className="font-medium mb-2">Locations</h2>
        <ul className="list-disc pl-5">
          {locations.map((l)=> (
            <li key={l.id}>{l.name} – {l.address}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}
