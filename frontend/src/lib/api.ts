const isServer = typeof window === "undefined";

export const API = isServer
    ? "http://backend:8000"
    : process.env.NEXT_PUBLIC_API_URL || "";

export const api = (path: string) =>
    path.startsWith("/") ? `${API}${path}` : `${API}/${path}`;
