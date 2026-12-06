function parseApiError(err: any): { status?: number; message: string; raw?: string } {
  const raw = String(err?.message ?? err ?? "Error");

  // 1) If errors are thrown as "409: {...json...}"
  const m = raw.match(/^(\d{3})\s*:\s*(.*)$/);
  if (m) {
    const status = Number(m[1]);
    const tail = m[2];

    // the tail may be JSON
    try {
      const obj = JSON.parse(tail);
      const msg =
        obj?.detail ??
        obj?.message ??
        obj?.error ??
        (typeof obj === "string" ? obj : null);

      if (msg) return { status, message: String(msg), raw };
    } catch {
      // the tail is not JSON; use plain text
      return { status, message: tail || "Error", raw };
    }

    return { status, message: "Error", raw };
  }

  // 2) If err is already an object with response/data (Axios-like or a custom fetch wrapper)
  const status = err?.status ?? err?.response?.status;
  const detail =
    err?.detail ??
    err?.response?.data?.detail ??
    err?.data?.detail ??
    err?.response?.data?.message ??
    err?.data?.message;

  if (detail) return { status, message: String(detail), raw };

  // 3) fallback
  return { status, message: raw, raw };
}

export default parseApiError;