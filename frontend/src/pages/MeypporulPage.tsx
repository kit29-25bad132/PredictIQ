import React, { useEffect, useRef, useState } from 'react';
import { FlaskConical, ShieldCheck, Search, ClipboardCheck, RotateCcw, Save } from 'lucide-react';
import api from '../services/api';
import type { ResearchAssessment, ResearchScenario, ResearchStatus, VerificationObservation, VerificationResult, InvestigationRecord } from '../types/meypporul';

const scenarios = ['Normal operation', 'Measurement abnormality only', 'Machine abnormality only', 'Combined abnormality', 'Unsupported operating conditions'];
const channelLabels = ['Temperature proxy', 'Vibration proxy', 'Current proxy', 'Speed proxy'];
const field = 'mt-1 w-full rounded-lg border border-slate-600 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-cyan-400 focus:outline-none focus:ring-1 focus:ring-cyan-400 disabled:opacity-60';
const button = 'rounded-lg border border-slate-600 px-4 py-2 text-sm font-semibold text-slate-200 hover:border-cyan-400 focus-visible:outline focus-visible:outline-2 focus-visible:outline-cyan-400 disabled:cursor-not-allowed disabled:opacity-40';
const primary = `${button} border-cyan-500 bg-cyan-500/15 text-cyan-200`;
const panel = 'rounded-2xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6';
const percent = (n: number) => `${(n * 100).toFixed(1)}%`;
const humanize = (text: string) => text.toLowerCase().replaceAll('_', ' ');

function Observations({ title, items }: { title: string; items: string[] }) {
  return <div><h3 className="text-sm font-semibold text-slate-200">{title}</h3><ul className="mt-2 space-y-2 text-sm text-slate-400">{(items.length ? items : ['None recorded.']).map((item, i) => <li key={i}>{item}</li>)}</ul></div>;
}

function Signals({ scenario }: { scenario: ResearchScenario }) {
  return <div className="mt-5 grid gap-3 sm:grid-cols-2">{channelLabels.map((label, column) => {
    const values = scenario.inference_input.normalized_signals.map(row => row[column]);
    const finite = values.filter((v): v is number => v !== null);
    const low = Math.min(...finite), high = Math.max(...finite), range = high - low || 1;
    let path = '', connected = false;
    values.forEach((v, i) => { if (v === null) { connected = false; return; } path += `${connected ? 'L' : 'M'}${5 + i * 290 / 47},${70 - (v - low) / range * 60} `; connected = true; });
    return <figure key={label} className="rounded-lg bg-slate-950 p-3"><figcaption className="text-xs text-slate-300">{label} · normalized · {low.toFixed(2)}–{high.toFixed(2)}</figcaption><svg viewBox="0 0 300 80" role="img" aria-label={`${label}, 48 synthetic samples, independently scaled`} className="mt-1 h-20 w-full"><path d={path} fill="none" stroke="#22d3ee" strokeWidth="1.8" /></svg></figure>;
  })}</div>;
}

export default function MeypporulPage() {
  const [selected, setSelected] = useState(0);
  const [scenario, setScenario] = useState<ResearchScenario | null>(null);
  const [initial, setInitial] = useState<ResearchAssessment | null>(null);
  const [verification, setVerification] = useState<VerificationResult | null>(null);
  const [runtime, setRuntime] = useState<ResearchStatus | null>(null);
  const [runtimeError, setRuntimeError] = useState('');
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [reveal, setReveal] = useState(false);
  const [source, setSource] = useState<VerificationObservation['source_type']>('USER_SUPPLIED');
  const [channel, setChannel] = useState<VerificationObservation['channel']>('temperature_proxy');
  const [outcome, setOutcome] = useState<VerificationObservation['outcome']>('INCONCLUSIVE');
  const [observation, setObservation] = useState('');
  const [provenance, setProvenance] = useState('');
  const [reference, setReference] = useState('');
  const [review, setReview] = useState('');
  const [acknowledged, setAcknowledged] = useState(false);
  const [saved, setSaved] = useState<InvestigationRecord | null>(null);
  const [loaded, setLoaded] = useState<InvestigationRecord | null>(null);
  const [recordId, setRecordId] = useState('');
  const [readBack, setReadBack] = useState(false);
  const generation = useRef(0);
  const running = useRef(false);
  const controller = useRef<AbortController | null>(null);
  const saveId = useRef<string | null>(null);

  useEffect(() => {
    const abort = new AbortController();
    api.getMeypporulStatus(abort.signal).then(setRuntime).catch(e => { if (!abort.signal.aborted) setRuntimeError(e.message); });
    return () => { abort.abort(); controller.current?.abort(); generation.current++; };
  }, []);

  // One operation at a time, with cancellation and a generation check for reset/unmount.
  const perform = async (label: string, work: (signal: AbortSignal, current: () => boolean) => Promise<void>) => {
    if (running.current) return;
    running.current = true;
    const token = ++generation.current;
    const abort = new AbortController(); controller.current = abort;
    const current = () => token === generation.current && !abort.signal.aborted;
    setBusy(label); setError('');
    try { await work(abort.signal, current); }
    catch (e) { if (current()) setError(e instanceof Error ? e.message : 'Request failed. Please retry.'); }
    finally { if (current()) { running.current = false; setBusy(''); } }
  };

  const reset = () => {
    generation.current++; controller.current?.abort(); running.current = false; saveId.current = null;
    setBusy(''); setError(''); setScenario(null); setInitial(null); setVerification(null); setReveal(false);
    setObservation(''); setProvenance(''); setReference(''); setOutcome('INCONCLUSIVE'); setSource('USER_SUPPLIED');
    setReview(''); setAcknowledged(false); setSaved(null); setLoaded(null); setRecordId(''); setReadBack(false);
  };
  const invalidateReview = () => { setAcknowledged(false); saveId.current = null; };
  const editVerification = () => { setVerification(null); invalidateReview(); };
  const run = () => perform('Executing research inference…', async (signal, current) => {
    const candidate = await api.getMeypporulScenario(selected, signal);
    const response = await api.inferMeypporulResearch(candidate.inference_input, signal);
    if (current()) { setScenario(candidate); setInitial(response); setVerification(null); setSaved(null); setReveal(false); invalidateReview(); }
  });
  const verify = (e: React.FormEvent) => {
    e.preventDefault();
    const value = reference.trim() === '' ? null : Number(reference);
    if (value !== null && !Number.isFinite(value)) { setError('Reference value must be finite.'); return; }
    if (!scenario || observation.trim().length < 5 || provenance.trim().length < 5) { setError('Provide an observation and its provenance (at least five characters each).'); return; }
    const evidence: VerificationObservation = { source_type: source, channel, outcome, observation: observation.trim(), provenance: provenance.trim(), reference_value: value };
    void perform('Reconsidering supplied evidence…', async (signal, current) => {
      const response = await api.submitMeypporulVerification({ scenario_id: scenario.scenario_id, verification: evidence }, signal);
      if (current()) { setVerification(response); invalidateReview(); }
    });
  };
  const save = (e: React.FormEvent) => {
    e.preventDefault();
    if (!scenario || !acknowledged || review.trim().length < 5) { setError('Review the evidence and enter your observations before saving.'); return; }
    if (!saveId.current) saveId.current = crypto.randomUUID();
    const request = { request_id: saveId.current, scenario_id: scenario.scenario_id, verification: verification?.verification ?? null, review: { observations: review.trim(), acknowledged } };
    void perform('Saving the reviewed investigation…', async (signal, current) => {
      const record = await api.saveMeypporulInvestigation(request, signal);
      if (current()) { setSaved(record); setRecordId(record.investigation_id); }
    });
  };
  const retrieve = () => perform('Reading persisted investigation…', async (signal, current) => {
    const record = await api.getMeypporulInvestigation(recordId.trim(), signal);
    if (current()) { setLoaded(record); setReadBack(true); }
  });
  const active = verification?.updated_assessment ?? initial;
  const locked = !!busy || !!saved;
  const hasUnsubmittedEvidence = !verification && !!(observation.trim() || provenance.trim() || reference.trim());

  return <div className="space-y-6 text-slate-200">
    <header className="flex flex-wrap items-start justify-between gap-4"><div><p className="text-xs font-semibold uppercase tracking-widest text-cyan-400">MEYPPORUL · Detect. Investigate. Verify. Learn.</p><h1 className="mt-2 text-2xl font-bold sm:text-3xl">Evidence before diagnosis</h1><p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">Investigate machine and measurement uncertainty using reproducible synthetic observations. Engineering review remains essential.</p></div><button className={button} onClick={reset} disabled={!!busy}><RotateCcw className="mr-2 inline h-4 w-4" />Reset investigation</button></header>
    <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-sm leading-6 text-amber-200">Synthetic research mode · These normalized signals are not physical asset readings. Model acceptance and human review do not confirm a physical fault.</div>
    <div role="status" aria-live="polite" className="min-h-6 text-sm text-cyan-300">{busy || (saved ? 'Investigation saved by the backend.' : '')}</div>
    {error && <div role="alert" className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200">{error}</div>}
    {runtimeError && <div role="alert" className="text-sm text-amber-200">Runtime status unavailable: {runtimeError}. Requests will report their actual result.</div>}
    {runtime && !runtime.model_available && <div role="alert" className="text-sm text-amber-200">{runtime.model_message}</div>}

    <section className={panel} aria-labelledby="research-laboratory"><h2 id="research-laboratory" className="flex items-center gap-2 text-lg font-semibold"><FlaskConical className="h-5 w-5 text-cyan-400" />1. Research laboratory</h2><p className="mt-2 text-sm text-slate-400">Choose a class-selected example or an out-of-envelope context. Labels select the example; predictions come from the trained model.</p><div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-end"><label className="flex-1 text-sm">Synthetic scenario<select className={field} value={selected} disabled={locked} onChange={e => { reset(); setSelected(Number(e.target.value)); }}>{scenarios.map((name, i) => <option key={name} value={i}>{name}</option>)}</select></label><button className={primary} disabled={locked} onClick={run}>Execute inference</button></div>
      {scenario && <><p className="mt-4 text-sm text-slate-300">{scenario.description}</p><Signals scenario={scenario} /><p className="mt-2 text-xs text-slate-500">48 samples per channel; separate plot scales. Gaps represent missing observations.</p><button className={`${button} mt-4`} onClick={() => setReveal(!reveal)}>{reveal ? 'Hide' : 'Reveal'} synthetic ground truth</button>{reveal && <p className="mt-3 text-sm text-amber-200">Generated label: {scenario.ground_truth}. Ground truth was excluded from inference features.</p>}</>}
    </section>

    {active && initial && <>
      <section className={panel}><h2 className="flex items-center gap-2 text-lg font-semibold"><ShieldCheck className="h-5 w-5 text-cyan-400" />2. Dual health intelligence</h2><div className="mt-4 grid gap-4 md:grid-cols-3"><div className="rounded-xl bg-slate-950 p-4"><p className="text-sm text-slate-400">Machine abnormality probability</p><p className="mt-2 text-2xl font-semibold">{percent(active.marginals.machine_abnormality)}</p><p className="mt-1 text-xs text-slate-500">P(H2) + P(H3)</p></div><div className="rounded-xl bg-slate-950 p-4"><p className="text-sm text-slate-400">Measurement abnormality probability</p><p className="mt-2 text-2xl font-semibold">{percent(active.marginals.measurement_abnormality)}</p><p className="mt-1 text-xs text-slate-500">P(H1) + P(H3)</p></div><div className={`rounded-xl border p-4 ${active.accepted ? 'border-emerald-500/40 bg-emerald-500/10' : 'border-amber-500/40 bg-amber-500/10'}`}><p className="text-sm">{active.accepted ? 'Accepted for engineering review' : 'Unresolved · verification required'}</p><p className="mt-2 font-semibold">{active.assessment}</p></div></div>
        <div className="mt-5 grid gap-3 sm:grid-cols-2">{Object.entries<number>(active.probabilities).map(([name, value], i) => <div key={name}><p className="flex justify-between text-sm"><span>H{i} · {name}</span><span>{percent(value)}</span></p><div className="mt-2 h-2 rounded bg-slate-800"><div className="h-2 rounded bg-cyan-400" style={{ width: percent(value) }} /></div></div>)}</div><p className="mt-4 text-sm text-slate-400">Assurance: {active.assurance.reason_codes.length ? active.assurance.reason_codes.map(humanize).join(' · ') : 'Within training context, above the fitted confidence cutoff, singleton prediction set.'}</p><p className="mt-2 text-xs text-slate-500">Fitted cutoff {percent(active.assurance.confidence_threshold)} · Candidate set: {active.assurance.prediction_set.join(', ') || 'empty'}. Calibration is not a guarantee of correctness.</p>
      </section>

      <section className={panel}><h2 className="flex items-center gap-2 text-lg font-semibold"><Search className="h-5 w-5 text-cyan-400" />3. Evidence investigation</h2><p className="mt-2 text-sm text-slate-400">Normalized context: load {active.context.load.toFixed(4)} · speed {active.context.speed.toFixed(4)}. {active.assurance.within_training_envelope ? 'Inside' : 'Outside'} the training envelope.</p><div className="mt-5 grid gap-5 md:grid-cols-3"><Observations title="Supporting observations" items={active.cea.supporting} /><Observations title="Conflicting observations" items={active.cea.conflicting} /><Observations title="Missing evidence" items={active.cea.missing} /></div><div className="mt-5 overflow-x-auto"><table className="w-full text-left text-sm"><caption className="mb-2 text-left text-xs text-slate-400">Features from the current input; residuals are not causal proof.</caption><thead className="text-slate-400"><tr><th className="p-2">Channel</th><th className="p-2">Mean</th><th className="p-2">Missing</th><th className="p-2">Residual</th><th className="p-2">Half-window change</th></tr></thead><tbody>{active.evidence.map(row => <tr key={row.channel} className="border-t border-slate-800"><th className="p-2 font-normal">{humanize(row.channel)}</th><td className="p-2">{row.mean.toFixed(3)}</td><td className="p-2">{percent(row.missing_fraction)}</td><td className="p-2">{row.contextual_residual.toFixed(3)}</td><td className="p-2">{row.half_window_difference.toFixed(3)}</td></tr>)}</tbody></table></div></section>

      <section className={panel}><h2 className="text-lg font-semibold">4. Verification centre</h2><p className="mt-3 font-semibold text-cyan-300">{active.aer.recommended_action}</p><p className="mt-2 text-sm text-slate-300">{active.aer.why}</p><p className="mt-2 text-xs leading-5 text-amber-200">{active.aer.assumptions}</p><form onSubmit={verify} className="mt-5 space-y-4"><fieldset disabled={locked} className="grid gap-4 sm:grid-cols-2"><legend className="mb-3 text-sm text-slate-400">Supply your observation. No reference measurements are generated automatically.</legend><label className="text-sm">Evidence source<select className={field} value={source} onChange={e => { setSource(e.target.value as typeof source); editVerification(); }}><option value="USER_SUPPLIED">User-supplied observation</option><option value="SIMULATED_REFERENCE">Explicit simulated reference</option></select></label><label className="text-sm">Channel or context<select className={field} value={channel} onChange={e => { setChannel(e.target.value as typeof channel); editVerification(); }}>{['temperature_proxy', 'vibration_proxy', 'current_proxy', 'speed_proxy', 'operating_context'].map(c => <option key={c} value={c}>{humanize(c)}</option>)}</select></label><label className="text-sm sm:col-span-2">Verification observation<textarea className={field} required minLength={5} maxLength={2000} rows={3} value={observation} onChange={e => { setObservation(e.target.value); editVerification(); }} /></label><label className="text-sm">Source / provenance<input className={field} required minLength={5} maxLength={500} placeholder="Reference method, operator, time, and limitations" value={provenance} onChange={e => { setProvenance(e.target.value); editVerification(); }} /></label><label className="text-sm">Reference value (optional, normalized units)<input className={field} type="number" step="any" value={reference} onChange={e => { setReference(e.target.value); editVerification(); }} /></label><label className="text-sm">Your interpretation<select className={field} value={outcome} onChange={e => { setOutcome(e.target.value as typeof outcome); editVerification(); }}><option value="INCONCLUSIVE">Inconclusive</option><option value="CORROBORATES">Corroborates the assessment</option><option value="DISPUTES">Disputes the assessment</option></select></label></fieldset><button className={primary} type="submit" disabled={locked}>Submit evidence and reassess</button></form>
        {verification && <div className="mt-5 rounded-xl border border-amber-500/30 p-4"><div className="grid gap-4 sm:grid-cols-2"><div><p className="text-xs text-slate-400">Initial assessment</p><p className="mt-1 font-semibold">{verification.initial_assessment.assessment}</p></div><div><p className="text-xs text-slate-400">Updated assessment</p><p className="mt-1 font-semibold text-amber-200">{verification.updated_assessment.assessment}</p></div></div><p className="mt-3 text-sm text-slate-300">{verification.explanation}</p>{verification.comparison && <p className="mt-2 text-sm text-slate-400">Observed mean minus supplied reference: {verification.comparison.difference.toFixed(4)}. {verification.comparison.interpretation}</p>}</div>}
      </section>

      <section className={panel}><h2 className="flex items-center gap-2 text-lg font-semibold"><ClipboardCheck className="h-5 w-5 text-cyan-400" />5. Investigation record</h2><div className="mt-3 space-y-2 text-sm text-slate-400"><p>Initial: {initial.assessment} · Updated: {verification?.updated_assessment.assessment ?? 'No verification submitted'}</p><p>Evidence: {verification ? `${humanize(verification.verification.source_type)} — ${verification.verification.provenance}` : 'No independent verification recorded.'}</p><p>Remaining uncertainty: {active.cea.missing.join(' ')}</p><p>{runtime?.persistence_message ?? 'Persistence status will be confirmed by the save request.'}</p></div>
        <form onSubmit={save} className="mt-4 space-y-4"><label className="block text-sm">Engineer observations<textarea className={field} required minLength={5} maxLength={2000} rows={3} disabled={locked} value={review} onChange={e => { setReview(e.target.value); invalidateReview(); }} /></label><label className="flex items-start gap-3 text-sm leading-6"><input className="mt-1.5" type="checkbox" required disabled={locked} checked={acknowledged} onChange={e => { setAcknowledged(e.target.checked); saveId.current = null; }} /><span>I reviewed the initial assessment, supplied evidence and remaining uncertainty. This confirms review only, not a physical fault.</span></label>{hasUnsubmittedEvidence && <p className="text-sm text-amber-200">Submit the edited verification evidence before saving.</p>}<button className={primary} disabled={locked || !acknowledged || hasUnsubmittedEvidence || runtime?.persistence_enabled === false} type="submit"><Save className="mr-2 inline h-4 w-4" />Save reviewed investigation</button></form>
        {saved && <div role="status" className="mt-4 rounded-xl border border-emerald-500/40 bg-emerald-500/10 p-4 text-sm"><p className="font-semibold text-emerald-200">Backend confirmed durable save</p><p className="mt-2 break-all font-mono">{saved.investigation_id}</p><p className="mt-1">{saved.created_at} · {saved.model.version}</p><p className="mt-1">Review: {humanize(saved.review_status)}. Start a new investigation to change this record.</p></div>}
      </section>
    </>}

    <section className={panel}><h2 className="text-lg font-semibold">Retrieve your saved investigation</h2><p className="mt-2 text-sm text-slate-400">Read the saved record by ID, including after an application restart. Only the signed-in owner in this workspace can retrieve it.</p><div className="mt-3 flex flex-col gap-3 sm:flex-row"><label className="flex-1 text-sm">Investigation ID<input className={field} value={recordId} disabled={!!busy} onChange={e => { setRecordId(e.target.value); setReadBack(false); setLoaded(null); }} /></label><button className={`${button} self-end`} disabled={!!busy || !/^[0-9a-f-]{36}$/i.test(recordId.trim())} onClick={retrieve}>Read saved record</button></div>{readBack && loaded && <div role="status" className="mt-4 text-sm text-emerald-200"><p>Read-back confirmed: {loaded.scenario_name}, saved {loaded.created_at}.</p><p className="mt-1">Initial: {loaded.initial_assessment.assessment} · Updated: {loaded.reassessment?.updated_assessment.assessment ?? 'No verification'}</p><p className="mt-1">Engineer observations: {loaded.review.observations}</p><p className="mt-1">{humanize(loaded.review_status)} · Physical fault confirmation: no</p></div>}</section>

    <section className={panel}><h2 className="text-lg font-semibold">Same Alarm. Different Possible Causes.</h2><p className="mt-2 text-sm text-slate-400">Illustrative engineering examples; these physical-unit values are separate from synthetic model inference.</p><div className="mt-4 grid gap-4 md:grid-cols-3">{[['Corroborated observation', 'Reported 84°C · simulated reference 83°C', 'Elevated temperature is corroborated. Investigate machine behaviour and operating context.'], ['Measurement discrepancy', 'Reported 84°C · simulated reference 43°C', 'Investigate the measurement chain and reference reliability.'], ['Unresolved observation', 'Reported 84°C · reference unavailable', 'Obtain independent verification before attributing the cause.']].map(([title, subtitle, text]) => <article key={title} className="rounded-xl bg-slate-950 p-4"><h3 className="font-semibold">{title}</h3><p className="mt-2 text-sm text-cyan-300">{subtitle}</p><p className="mt-2 text-sm leading-6 text-slate-400">{text}</p></article>)}</div></section>
    <section className={panel} aria-labelledby="research-evidence"><h2 id="research-evidence" className="text-lg font-semibold">Research evidence workspace</h2><p className="mt-2 text-sm text-slate-400">Saved experiments are shown separately from this live synthetic inference. Expand only the evidence needed for review.</p><details className="mt-4 rounded-xl border border-slate-800 bg-slate-950 p-4"><summary className="cursor-pointer font-semibold text-cyan-200">December synthetic model and compact comparison</summary><div className="mt-3 grid gap-3 text-sm text-slate-300 sm:grid-cols-2"><p>Original model: 120 trees; trusted artifact is not deployed here.</p><p>Selected compact candidate: 30 trees, selected on development data only.</p><p>Familiar test: 86.35% accuracy, 79.65% confidence-gate coverage.</p><p>Shifted test: 81.65% accuracy, 49.60% confidence-gate coverage.</p><p>Windows reproduction: 513,615 bytes; median 2.42 ms; p95 3.11 ms.</p><p>Size reduction versus 120 trees: 75.19% locally (hardware-specific).</p></div><p className="mt-3 text-xs leading-5 text-amber-200">Confidence-only acceptance is not the full diagnostic assurance pipeline. The compact candidate is research-only and does not replace the production model.</p></details><details className="mt-3 rounded-xl border border-slate-800 bg-slate-950 p-4"><summary className="cursor-pointer font-semibold text-cyan-200">External hydraulic semi-synthetic evaluation</summary><div className="mt-3 space-y-2 text-sm text-slate-300"><p>UCI hydraulic test-rig recordings were combined with artificial measurement corruption; this is not physical sensor-fault validation.</p><p>Temporal RF was the strongest tested baseline at matched coverage. Full-RF assurance accepted 261/336 cases with 3.07% accepted error; the within-full-RF selective comparison reported 69.7% relative error reduction.</p><p>Coverage target: 80% was not achieved. External model results are not deployed in this Lab.</p></div></details><p className="mt-4 text-xs text-slate-500">Evidence classes: measured saved benchmark values, semi-synthetic evaluation, and proposed future work. No physical diagnosis, autonomous control, or unsupported superiority claim is made.</p></section>
    <footer className="text-xs leading-6 text-slate-500">Research transparency: December 1 synthetic generator family, scikit-learn 1.8.0. The four joint probabilities and their marginals are model outputs; evidence text and user observations are separate. No external-data model or physical sensor-fault validation is claimed. Live PredictIQ telemetry does not enter this research workflow.</footer>
  </div>;
}
