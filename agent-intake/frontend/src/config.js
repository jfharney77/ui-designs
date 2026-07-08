// Backend base URL. The design prototypes POST to port 8500; keep that default
// but allow an override via Vite env for other environments.
export const API_BASE =
  import.meta.env.VITE_API_BASE || "http://localhost:8500";
