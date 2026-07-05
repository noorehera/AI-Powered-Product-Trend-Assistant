const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function api<T>(path: string, options?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      ...options,
      headers: { "Content-Type": "application/json", ...options?.headers },
    });
  } catch {
    throw new Error(
      `Cannot reach API at ${API_URL}. Start the backend: cd backend && PYTHONPATH=. uvicorn app.main:app --port 8000`
    );
  }
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export const getProducts = () => api<Product[]>("/api/products");
export const getProduct = (id: number) => api<ProductDetail>(`/api/products/${id}`);
export const queryAssistant = (question: string) =>
  api<QueryResult>("/api/query", { method: "POST", body: JSON.stringify({ question }) });
export const getAudit = () => api<AuditEvent[]>("/api/audit");
export const getCompleteness = () => api<Completeness>("/api/health/completeness");
export const ingestDsld = (keyword: string, limit = 20) =>
  api<{ imported: number; skipped: number }>("/api/ingest/dsld", {
    method: "POST", body: JSON.stringify({ keyword, limit }),
  });
export const runAgents = async () => {
  await api("/api/agents/match-categories", { method: "POST" });
  await api("/api/agents/attribute-revenue", { method: "POST" });
};

export interface Product {
  id: number; sku: string | null; brand: string | null;
  name: string; revenue: number | null; dsld_id: string | null;
}
export interface ProductDetail extends Product {
  claims: { id: number; claim_text: string; confidence: number }[];
  ingredients: { id: number; ingredient_name: string; dosage: string | null; rank: number }[];
  categories: string[];
}
export interface QueryResult {
  answer: string; sources: Record<string, unknown>[];
  agent_run_id: number; trace_id: string;
}
export interface AuditEvent {
  id: number; entity_type: string; field: string;
  old_value: string | null; new_value: string | null;
  user: string; reason: string | null; created_at: string;
}
export interface Completeness {
  total_products: number; fully_analyzed: number; completeness_pct: number;
}
