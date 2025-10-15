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

export default function BookPage() {
  const [locations, setLocations] = useState<any[]>([]);
  const [locationId, setLocationId] = useState<number | null>(null);
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const [slots, setSlots] = useState<any[]>([]);
  const [message, setMessage] = useState<string | null>(null);
  const authFetch = useAuthFetch();

  useEffect(() => {
    (async () => {
      const res = await authFetch(process.env.NEXT_PUBLIC_API_BASE + "/locations");
      if (res.status === 401) { window.location.href = "/login"; return; }
      const data = await res.json();
      setLocations(data);
      if (data[0]) setLocationId(data[0].id);
    })();
  }, []);

  async function search() {
    setMessage(null);
    const url = new URL(process.env.NEXT_PUBLIC_API_BASE + "/bookings/search");
    url.searchParams.set("location_id", String(locationId));
    url.searchParams.set("start_time", start);
    url.searchParams.set("end_time", end);
    const res = await authFetch(url.toString());
    const data = await res.json();
    setSlots(data);
  }

  async function book(slotId: number) {
    setMessage(null);
    const res = await authFetch(process.env.NEXT_PUBLIC_API_BASE + "/bookings", {
      method: "POST",
      body: JSON.stringify({ slot_id: slotId, start_time: start, end_time: end }),
    });
    if (!res.ok) { setMessage("Booking failed"); return; }
    const booking = await res.json();
    const invRes = await authFetch(process.env.NEXT_PUBLIC_API_BASE + "/payments/create/" + booking.id, { method: "POST" });
    const invoice = await invRes.json();
    await authFetch(process.env.NEXT_PUBLIC_API_BASE + "/payments/pay/" + invoice.id, { method: "POST" });
    setMessage("Booked and paid. Booking ID: " + booking.id);
  }

  return (
    <div className="p-6 space-y-4">
      <h1 className="text-2xl font-semibold">Book a Slot</h1>
      {message && <p className="text-green-700">{message}</p>}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm">Location</label>
          <select className="mt-1 w-full border rounded px-3 py-2" value={locationId ?? undefined} onChange={(e)=>setLocationId(Number(e.target.value))}>
            {locations.map((l) => (
              <option key={l.id} value={l.id}>{l.name}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-sm">Start</label>
          <input type="datetime-local" className="mt-1 w-full border rounded px-3 py-2" value={start} onChange={(e)=>setStart(e.target.value)} />
        </div>
        <div>
          <label className="block text-sm">End</label>
          <input type="datetime-local" className="mt-1 w-full border rounded px-3 py-2" value={end} onChange={(e)=>setEnd(e.target.value)} />
        </div>
      </div>
      <button className="bg-blue-600 text-white px-4 py-2 rounded" onClick={search}>Search</button>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
        {slots.map((s) => (
          <div key={s.id} className="border rounded p-4">
            <div className="font-medium">{s.code}</div>
            <div className="text-sm text-gray-500">{s.slot_type}</div>
            <button className="mt-2 bg-green-600 text-white px-3 py-1 rounded" onClick={()=>book(s.id)}>Book</button>
          </div>
        ))}
      </div>
    </div>
  );
}
