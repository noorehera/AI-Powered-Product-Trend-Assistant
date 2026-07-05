"use client";
import { useEffect, useState } from "react";
import {
  getProducts, getCompleteness, queryAssistant, ingestDsld, runAgents, getAudit,
  type Product, type Completeness, type AuditEvent,
} from "@/lib/api";

export default function Dashboard() {
  const [products, setProducts] = useState<Product[]>([]);
  const [stats, setStats] = useState<Completeness | null>(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [traceId, setTraceId] = useState("");
  const [audit, setAudit] = useState<AuditEvent[]>([]);
  const [loading, setLoading] = useState(false);
  const [keyword, setKeyword] = useState("Vitamin D");

  const refresh = async () => {
    setProducts(await getProducts());
    setStats(await getCompleteness());
    setAudit(await getAudit());
  };

  useEffect(() => { refresh().catch(console.error); }, []);

  const handleIngest = async () => {
    setLoading(true);
    try {
      const r = await ingestDsld(keyword, 15);
      alert(`Imported ${r.imported}, skipped ${r.skipped}`);
      await refresh();
    } finally { setLoading(false); }
  };

  const handleRunPipeline = async () => {
    setLoading(true);
    try {
      for (const p of products.slice(0, 10)) {
        await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/agents/extract/${p.id}`, { method: "POST" });
      }
      await runAgents();
      await refresh();
      alert("Pipeline complete");
    } finally { setLoading(false); }
  };

  const handleAsk = async () => {
    if (!question.trim()) return;
    setLoading(true);
    try {
      const r = await queryAssistant(question);
      setAnswer(r.answer);
      setTraceId(r.trace_id);
    } finally { setLoading(false); }
  };

  return (
    <div className="space-y-8">
      <section className="grid gap-4 md:grid-cols-3">
        <StatCard label="Products" value={stats?.total_products ?? 0} />
        <StatCard label="Fully Analyzed" value={stats?.fully_analyzed ?? 0} />
        <StatCard label="Completeness" value={`${stats?.completeness_pct ?? 0}%`} />
      </section>

      <section className="rounded-lg border bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-lg font-medium">Data Ingestion</h2>
        <div className="flex flex-wrap gap-3">
          <input className="rounded border px-3 py-2" value={keyword} onChange={e => setKeyword(e.target.value)} placeholder="DSLD keyword" />
          <button onClick={handleIngest} disabled={loading} className="rounded bg-emerald-600 px-4 py-2 text-white hover:bg-emerald-700 disabled:opacity-50">Import from DSLD</button>
          <button onClick={handleRunPipeline} disabled={loading || !products.length} className="rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700 disabled:opacity-50">Run Analysis Pipeline</button>
        </div>
      </section>

      <section className="rounded-lg border bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-lg font-medium">Ask Assistant</h2>
        <div className="flex gap-3">
          <input className="flex-1 rounded border px-3 py-2" value={question} onChange={e => setQuestion(e.target.value)}
            placeholder="e.g. What are the top hero ingredients?" onKeyDown={e => e.key === "Enter" && handleAsk()} />
          <button onClick={handleAsk} disabled={loading} className="rounded bg-emerald-600 px-4 py-2 text-white">Ask</button>
        </div>
        {answer && (
          <div className="mt-4 rounded bg-slate-50 p-4">
            <pre className="whitespace-pre-wrap text-sm">{answer}</pre>
            {traceId && <p className="mt-2 text-xs text-slate-400">Trace: {traceId}</p>}
          </div>
        )}
      </section>

      <section className="rounded-lg border bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-lg font-medium">Products ({products.length})</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead><tr className="border-b"><th className="py-2">Brand</th><th>Name</th><th>Revenue</th></tr></thead>
            <tbody>
              {products.slice(0, 20).map(p => (
                <tr key={p.id} className="border-b hover:bg-slate-50">
                  <td className="py-2">{p.brand}</td>
                  <td>{p.name}</td>
                  <td>{p.revenue ? `$${p.revenue.toLocaleString()}` : "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="rounded-lg border bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-lg font-medium">Audit Log</h2>
        {audit.length === 0 ? <p className="text-sm text-slate-500">No overrides yet</p> : (
          <ul className="space-y-2 text-sm">
            {audit.map(a => (
              <li key={a.id} className="rounded border p-2">
                <span className="font-medium">{a.entity_type}</span> #{a.entity_id}: {a.field} changed by {a.user}
                {a.reason && <span className="text-slate-500"> — {a.reason}</span>}
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-lg border bg-white p-6 shadow-sm">
      <p className="text-sm text-slate-500">{label}</p>
      <p className="mt-1 text-3xl font-semibold text-emerald-700">{value}</p>
    </div>
  );
}
