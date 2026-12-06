function getNiceErrorMessage(err: any): string {
  const raw = String(err?.message ?? err ?? "Error");

  // format "409: {...json...}"
  const m = raw.match(/^\d{3}\s*:\s*(.*)$/);
  if (m) {
    const tail = m[1];
    try {
      const obj = JSON.parse(tail);
      const msg = obj?.detail ?? obj?.message ?? obj?.error;
      if (msg) return String(msg);
    } catch {
      if (tail) return tail;
    }
  }

  // axios-like / fetch-wrapper-like
  const msg =
    err?.detail ??
    err?.response?.data?.detail ??
    err?.data?.detail ??
    err?.response?.data?.message ??
    err?.data?.message;

  return msg ? String(msg) : raw;
}

export default getNiceErrorMessage;