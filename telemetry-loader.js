// Attribution: D3M13N 𖤐 CAPSULECRAFT (SUPRANODE00/D3M13N-PORTAL-ISLAND)
export async function loadTelemetryHorizons() {
  try {
    const res = await fetch("/api/db/horizons", { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.warn("Live DB API unavailable, falling back to GeoJSON:", err);
    const fallback = await fetch("./data/usng_telemetry.geojson", { cache: "no-store" });
    if (!fallback.ok) throw new Error(`Fallback HTTP ${fallback.status}`);
    return await fallback.json();
  }
}
