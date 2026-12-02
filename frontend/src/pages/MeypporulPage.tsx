import React, { useState } from 'react';
import api from '../services/api';

/** Advisory workspace. It uses backend evidence, never browser-side diagnosis. */
export default function MeypporulPage() {
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [scenario, setScenario] = useState<any>(null);
  const [research, setResearch] = useState<any>(null);
  const [revealTruth, setRevealTruth] = useState(false);
  const runExample = async () => {
    setLoading(true); setError(null);
    try {
      setResult(await api.assessMeypporul({ series: { temperature: [30, 30, 30, 30], vibration: [1.2, 1.2, 1.2, 1.2] } }));
    } catch (err: any) { setError(err.message || 'Assessment request failed'); }
    finally { setLoading(false); }
  };
  const runScenario = async (caseId: number) => {
    setLoading(true); setError(null); setRevealTruth(false);
    try { const item = await api.getMeypporulScenario(caseId); setScenario(item); setResearch(await api.inferMeypporulResearch(item.inference_input)); }
    catch (err: any) { setError(err.message || 'Research inference failed'); } finally { setLoading(false); }
  };
  return <section className="space-y-6">
    <header><p className="text-xs font-mono text-cyan-400">MEYPPORUL / RESEARCH ADVISORY</p><h1 className="mt-1 text-2xl font-bold text-white">Evidence-aware diagnostic investigation</h1><p className="mt-2 max-w-3xl text-sm text-slate-400">Separates rule-based machine-condition indicators from measurement-integrity evidence. This live workspace does not apply the normalized synthetic research model to physical-unit telemetry.</p></header>
    <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-100">Advisory only: no autonomous control, no validated physical diagnosis, and no calibrated probability is displayed.</div>
    <button onClick={runExample} disabled={loading} className="rounded-lg bg-cyan-500 px-4 py-2 text-sm font-bold text-slate-950 disabled:opacity-50">{loading ? 'Assessing…' : 'Run transparent sample assessment'}</button>
    {error && <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200">{error}</div>}
    {result && <div className="grid gap-4 lg:grid-cols-2">
      <article className="rounded-xl border border-slate-700 bg-slate-900/60 p-5"><h2 className="font-semibold text-white">Dual health assessment</h2><dl className="mt-3 space-y-2 text-sm"><div><dt className="text-slate-400">Machine health</dt><dd>{result.machine_health}</dd></div><div><dt className="text-slate-400">Measurement health</dt><dd>{result.measurement_health}</dd></div><div><dt className="text-slate-400">Proposed hypothesis</dt><dd className="font-mono text-cyan-300">{result.proposed_hypothesis}</dd></div><div><dt className="text-slate-400">Assurance</dt><dd>{result.assurance_status}</dd></div></dl></article>
      <article className="rounded-xl border border-slate-700 bg-slate-900/60 p-5"><h2 className="font-semibold text-white">Verification centre</h2><p className="mt-3 text-sm text-slate-300">{result.aer?.recommended_action}</p><p className="mt-3 text-xs text-slate-500">{result.aer?.provenance}</p></article>
    </div>}
    <section className="rounded-xl border border-cyan-500/30 bg-slate-900/60 p-5"><h2 className="font-semibold text-white">Research laboratory — synthetic only</h2><p className="mt-2 text-sm text-slate-400">Actual inference on normalized synthetic signals. Ground truth is not sent as model input.</p><div className="mt-4 flex flex-wrap gap-2">{['Normal','Measurement only','Machine only','Both','Unsupported context'].map((label, id) => <button key={label} onClick={() => runScenario(id)} disabled={loading} className="rounded border border-slate-600 px-3 py-2 text-xs text-slate-200 hover:border-cyan-400">{label}</button>)}</div>{research && <div className="mt-5 grid gap-4 md:grid-cols-2"><div><p className="text-xs text-slate-400">Assessment</p><p className="font-mono text-cyan-300">{research.assessment}</p><p className="mt-2 text-xs text-slate-400">{research.accepted ? 'Accepted for engineering review' : 'Abstained: review required'}</p><div className="mt-3 space-y-1 text-xs">{Object.entries(research.probabilities || {}).map(([name, value]) => <div key={name}>{name}: {(Number(value) * 100).toFixed(1)}%</div>)}</div></div><div><p className="text-xs text-slate-400">Assurance</p><pre className="mt-1 overflow-auto text-xs text-slate-300">{JSON.stringify(research.assurance, null, 2)}</pre><button onClick={() => setRevealTruth(!revealTruth)} className="mt-3 rounded border border-amber-500/50 px-3 py-1 text-xs text-amber-200">{revealTruth ? 'Hide' : 'Reveal'} synthetic ground truth</button>{revealTruth && <p className="mt-2 text-sm text-amber-200">Generated label: {scenario?.ground_truth}</p>}</div></div>}</section>
    <section className="rounded-xl border border-slate-700 bg-slate-900/60 p-5"><h2 className="font-semibold text-white">Same Alarm. Different Possible Causes.</h2><div className="mt-3 grid gap-3 md:grid-cols-3 text-sm"><p><b>Corroborated 84°C</b><br/><span className="text-slate-400">Illustrative reference 83°C: investigate machine behaviour and operating context.</span></p><p><b>Discrepant 84°C</b><br/><span className="text-slate-400">Illustrative reference 43°C: investigate the measurement chain.</span></p><p><b>Reference unavailable</b><br/><span className="text-slate-400">Remain unresolved; request verification. These examples are not synthetic-model inputs.</span></p></div></section>
  </section>;
}
