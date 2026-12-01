import { lazy, Suspense, useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth, API } from '../context/auth';
import AuthModal from './AuthModal';
const Editor = lazy(() => import('./CodeEditor'));
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

const LANGUAGES = [
  { id: 'python', label: 'Python 3', ext: 'py', monaco: 'python' },
  { id: 'cpp', label: 'C++17', ext: 'cpp', monaco: 'cpp' },
  { id: 'java', label: 'Java 17', ext: 'java', monaco: 'java' },
];

const STATUS_META = {
  IE: { label: 'Judge unavailable', color: 'var(--amber)', bg: 'var(--amber-dim)', icon: null },
  P: { label: 'Running...', color: 'var(--blue)', bg: 'var(--blue-dim)', icon: null },
  A: { label: 'Accepted', color: 'var(--green)', bg: 'var(--green-dim)', icon: '✓' },
  WA: { label: 'Wrong Answer', color: 'var(--red)', bg: 'var(--red-dim)', icon: '✗' },
  TLE: { label: 'Time Limit Exceeded', color: 'var(--amber)', bg: 'var(--amber-dim)', icon: '⏱' },
  CE: { label: 'Compilation Error', color: 'var(--amber)', bg: 'var(--amber-dim)', icon: '✗' },
  RE: { label: 'Runtime Error', color: 'var(--red)', bg: 'var(--red-dim)', icon: '✗' },
};

// Generic fallbacks if the problem doesn't have a specific template
const GLOBAL_BOILERPLATES = {
  python: `class Solution:\n    def solve(self, nums: list[int]) -> int:\n        # Write your solution here\n        pass\n`,
  cpp: `class Solution {\npublic:\n    int solve(vector<int>& nums) {\n        // Write your solution here\n        return 0;\n    }\n};\n`,
  java: `class Solution {\n    public int solve(int[] nums) {\n        // Write your solution here\n        return 0;\n    }\n}\n`,
};

function timeAgo(dateStr) {
  const diff = Date.now() - new Date(dateStr).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

const mono = { fontFamily: 'var(--font-mono)', fontSize: 12, whiteSpace: 'pre-wrap', wordBreak: 'break-word', margin: 0 };

// Small labelled monospace block (Input / Output / Expected)
function IOBlock({ label, value, color }) {
  return (
    <div style={{ marginTop: 8 }}>
      <div style={{ fontSize: 10, textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--text-muted)', marginBottom: 4 }}>{label}</div>
      <pre style={{ ...mono, color: color || 'var(--text-secondary)', background: 'var(--bg-base)', border: '1px solid var(--border)', borderRadius: 6, padding: '8px 10px' }}>
        {value === '' || value == null ? '(empty)' : String(value)}
      </pre>
    </div>
  );
}

// ── Route-level loader: reads the param, fetches detail, shows loading / error ──
export default function WorkspacePage() {
  const { slug } = useParams();
  return <ProblemLoader key={slug} slug={slug} />;
}

function ProblemLoader({ slug }) {
  const navigate = useNavigate();
  const [problem, setProblem] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    const controller = new AbortController();
    const url = /^\d+$/.test(slug) ? `${API}/problems/${slug}/` : `${API}/problems/slug/${slug}/`;
    fetch(url, { signal: controller.signal })
      .then(r => r.ok ? r.json() : Promise.reject())
      .then(setProblem)
      .catch(() => { if (!controller.signal.aborted) setError('Could not load this problem.'); });
    return () => controller.abort();
  }, [slug]);

  if (error || !problem) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100vh', gap: 16, background: 'var(--bg-base)' }}>
        {error ? (
          <>
            <p style={{ color: 'var(--red)' }}>{error}</p>
            <button className="btn btn-ghost" onClick={() => navigate('/')}>← Back to problems</button>
          </>
        ) : (
          <>
            <div className="spinner" />
            <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>Loading problem...</p>
          </>
        )}
      </div>
    );
  }

  return <Workspace problem={problem} onBack={() => navigate('/')} />;
}

function Workspace({ problem, onBack }) {
  const { user, authFetch, setQuota } = useAuth();

  const [lang, setLang] = useState('python');
  const [drafts, setDrafts] = useState({});
  const code = drafts[lang] ?? problem.templates?.[lang] ??
    (lang === 'python' && problem.boilerplate_code || GLOBAL_BOILERPLATES[lang]);
  const [tab, setTab] = useState('description');
  const [submitting, setSubmitting] = useState(false);
  const [latestResult, setLatestResult] = useState(null);
  const [allSubmissions, setAllSubmissions] = useState([]);
  const [subsLoading, setSubsLoading] = useState(false);
  const [viewingCode, setViewingCode] = useState(null);
  const [pollTimer, setPollTimer] = useState(null);
  const [aiLoading, setAiLoading] = useState(false);
  const [aiResult, setAiResult] = useState(null);
  const [aiError, setAiError] = useState(null);
  const [submitError, setSubmitError] = useState('');
  const [showAuth, setShowAuth] = useState(false);

  // Run (custom/sample execution) state
  const [running, setRunning] = useState(false);
  const [runResult, setRunResult] = useState(null);
  const [runError, setRunError] = useState('');
  const [customInput, setCustomInput] = useState('');
  const [runTimer, setRunTimer] = useState(null);

  const loadSubmissions = useCallback(async () => {
    if (!user) return;
    setSubsLoading(true);
    try {
      const r = await authFetch(`${API}/submissions/?problem=${problem.id}`);
      if (r.ok) {
        const data = await r.json();
        const list = Array.isArray(data) ? data : (data.results || []);
        setAllSubmissions(list.filter(s => s.problem === problem.id));
      }
    } catch { /* silent */ }
    finally { setSubsLoading(false); }
  }, [user, problem.id, authFetch]);

  useEffect(() => {
    if (tab === 'submissions') loadSubmissions();
  }, [tab, loadSubmissions]);

  useEffect(() => () => { if (pollTimer) clearInterval(pollTimer); }, [pollTimer]);
  useEffect(() => () => { if (runTimer) clearInterval(runTimer); }, [runTimer]);

  const pollSubmission = useCallback((id) => {
    let attempts = 0;
    const MAX_ATTEMPTS = 60;

    const timer = setInterval(async () => {
      attempts++;
      if (attempts > MAX_ATTEMPTS) {
        clearInterval(timer);
        setSubmitting(false);
        setSubmitError('Still waiting for the judge. Check submission history for the final verdict.');
        return;
      }
      try {
        const r = await authFetch(`${API}/submissions/${id}/status/`);
        if (!r.ok) {
          if (r.status < 500) {
            clearInterval(timer);
            setSubmitting(false);
            setSubmitError('Submission result unavailable. Check your session and history.');
          }
          return;
        }
        const data = await r.json();
        const done = data.status !== 'P' && data.status !== 'Pending';
        setLatestResult(prev => ({ ...prev, ...data }));

        if (done) {
          clearInterval(timer);
          setSubmitting(false);
          setAllSubmissions(prev => prev.map(s => s.id === data.id ? { ...s, ...data } : s));
        }
      } catch { /* Network retry */ }
    }, 1500);
    setPollTimer(timer);
  }, [authFetch]);

  const handleSubmit = async () => {
    if (submitting) return;
    if (!user) { setShowAuth(true); return; }
    setSubmitting(true);
    setLatestResult(null);
    setAiResult(null);
    setSubmitError('');
    setTab('submissions');

    try {
      const r = await authFetch(`${API}/submissions/`, {
        method: 'POST',
        body: JSON.stringify({ problem: problem.id, code, language: lang }),
      });
      if (!r.ok) throw new Error();
      const data = await r.json();
      const pending = data;
      setLatestResult(pending);
      setAllSubmissions(prev => [pending, ...prev]);
      if (data.status === 'P') pollSubmission(data.id);
      else setSubmitting(false);
    } catch {
      setSubmitError('Could not reach the judge. Is the server running?');
      setSubmitting(false);
    }
  };

  const pollRun = useCallback((taskId) => {
    let attempts = 0;
    const MAX_ATTEMPTS = 60;
    const timer = setInterval(async () => {
      attempts++;
      if (attempts > MAX_ATTEMPTS) {
        clearInterval(timer);
        setRunning(false);
        setRunError('Timed out waiting for the run to finish.');
        return;
      }
      try {
        const r = await authFetch(`${API}/run/${taskId}/`);
        if (!r.ok) {
          if (r.status >= 500) return;
          clearInterval(timer);
          setRunning(false);
          setRunError('Run result unavailable. Sign in again or start a new run.');
          return;
        }
        const data = await r.json();
        if (data.state === 'SUCCESS') {
          clearInterval(timer);
          setRunning(false);
          setRunResult(data.result || {});
        } else if (data.state === 'FAILURE') {
          clearInterval(timer);
          setRunning(false);
          setRunError('The run failed to execute.');
        }
      } catch { /* retry */ }
    }, 1500);
    setRunTimer(timer);
  }, [authFetch]);

  const handleRun = async () => {
    if (running) return;
    if (!user) { setShowAuth(true); return; }
    setRunning(true);
    setRunResult(null);
    setRunError('');
    setTab('console');

    const body = { problem: problem.id, code, language: lang };
    if (customInput.trim()) body.stdin = customInput;

    try {
      const r = await authFetch(`${API}/run/`, { method: 'POST', body: JSON.stringify(body) });
      if (!r.ok) throw new Error();
      const data = await r.json();
      pollRun(data.task_id);
    } catch {
      setRunError('Could not reach the judge. Is the server running?');
      setRunning(false);
    }
  };

  const handleAIReview = async () => {
    if (!user) { setShowAuth(true); return; }
    setAiLoading(true);
    setAiError(null);
    setAiResult(null);
    setTab('ai');

    try {
      const r = await authFetch(`${API}/ai-review/`, {
        method: 'POST',
        body: JSON.stringify({
          code,
          problem_id: problem.id,
          error_message: latestResult ? STATUS_META[latestResult.status]?.label : 'General review',
        }),
      });
      const data = await r.json();
      if (!r.ok) throw new Error(data.error || 'AI review failed');
      setAiResult(data);
      setQuota(data.debugs_remaining);
    } catch (e) {
      setAiError(e.message);
    } finally {
      setAiLoading(false);
    }
  };

  const diffLabel = { E: 'Easy', M: 'Medium', H: 'Hard' };
  const diffClass = { E: 'badge-easy', M: 'badge-medium', H: 'badge-hard' };
  const currentLang = LANGUAGES.find(l => l.id === lang);
  const samples = problem.samples || [];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', background: 'var(--bg-base)' }}>
      {showAuth && <AuthModal onClose={() => setShowAuth(false)} />}

      {/* Code viewer overlay */}
      {viewingCode && (
        <div onClick={() => setViewingCode(null)} style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.75)', backdropFilter: 'blur(4px)', zIndex: 200, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 24 }}>
          <div onClick={e => e.stopPropagation()} style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border-light)', borderRadius: 'var(--radius-lg)', width: '100%', maxWidth: 720, maxHeight: '80vh', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
            <div style={{ padding: '14px 18px', borderBottom: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--text-muted)' }}>
                  {viewingCode.language} · {timeAgo(viewingCode.submitted_at)}
                </span>
                <span className={`badge`} style={{ color: STATUS_META[viewingCode.status]?.color, background: STATUS_META[viewingCode.status]?.bg, border: `1px solid ${STATUS_META[viewingCode.status]?.color}33` }}>
                  {STATUS_META[viewingCode.status]?.label}
                </span>
              </div>
              <button className="btn btn-ghost" onClick={() => setViewingCode(null)}>✕ Close</button>
            </div>
            <pre style={{ flex: 1, overflow: 'auto', padding: '16px 20px', fontFamily: 'var(--font-mono)', fontSize: 13, color: '#c9d1d9', margin: 0 }}>
              {viewingCode.code}
            </pre>
          </div>
        </div>
      )}

      {/* ── Top bar ── */}
      <header style={{ height: 52, background: 'var(--bg-surface)', borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 16px', flexShrink: 0 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <button className="btn btn-ghost" onClick={onBack}>← Problems</button>
          <span style={{ fontFamily: 'var(--font-head)', fontWeight: 600, fontSize: 14 }}>{problem.title}</span>
          <span className={`badge ${diffClass[problem.difficulty]}`}>{diffLabel[problem.difficulty]}</span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          {user && (
            <div style={{ padding: '3px 10px', background: 'var(--accent-dim)', border: '1px solid rgba(124,106,245,0.2)', borderRadius: 100, fontSize: 11, color: 'var(--accent)' }}>
              ✨ {user.ai_debugs_remaining}
            </div>
          )}
          <select value={lang} onChange={e => setLang(e.target.value)} style={{ background: 'var(--bg-elevated)', border: '1px solid var(--border)', color: 'var(--text-primary)', borderRadius: 'var(--radius-sm)', padding: '5px 10px', fontSize: 12 }}>
            {LANGUAGES.map(l => <option key={l.id} value={l.id}>{l.label}</option>)}
          </select>
          <button className="btn btn-ghost" onClick={handleAIReview} disabled={aiLoading}>
            {aiLoading ? '✨ Thinking...' : '✨ AI Hint'}
          </button>
          <button className="btn btn-ghost" onClick={handleRun} disabled={running || !problem.signature}>
            {running ? 'Running...' : '▷ Run'}
          </button>
          <button className="btn btn-primary" onClick={handleSubmit} disabled={submitting}>
            {submitting ? 'Running...' : '▶ Submit'}
          </button>
        </div>
      </header>

      {/* ── Body ── */}
      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        {/* LEFT PANEL */}
        <div style={{ width: '42%', borderRight: '1px solid var(--border)', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
          <div style={{ display: 'flex', borderBottom: '1px solid var(--border)', background: 'var(--bg-surface)' }}>
            {['description', 'console', 'submissions', 'ai'].map(id => (
              <button key={id} onClick={() => setTab(id)} style={{ padding: '10px 16px', fontSize: 13, background: 'transparent', cursor: 'pointer', color: tab === id ? 'var(--text-primary)' : 'var(--text-muted)', borderBottom: tab === id ? '2px solid var(--accent)' : '2px solid transparent', border: 'none' }}>
                {id.charAt(0).toUpperCase() + id.slice(1)}
              </button>
            ))}
          </div>

          <div style={{ flex: 1, overflow: 'auto', padding: '20px 24px' }}>
            {/* ── Description tab ── */}
            {tab === 'description' && (
              <div className="fade-in">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <h2 style={{ fontFamily: 'var(--font-head)', fontSize: 20, fontWeight: 700, marginBottom: 12 }}>
                    {problem.title}
                  </h2>
                  {problem.asked_by_faang && (
                    <span style={{ fontSize: 10, background: 'rgba(255,215,0,0.1)', color: '#FFD700', padding: '2px 8px', borderRadius: 4, border: '1px solid rgba(255,215,0,0.2)', fontWeight: 600 }}>
                      FAANG Favorite
                    </span>
                  )}
                </div>

                <div className="markdown-body" style={{ marginBottom: 20 }}>
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{problem.description || ''}</ReactMarkdown>
                </div>

                {/* Samples / Examples */}
                {samples.length > 0 && (
                  <div style={{ marginBottom: 24 }}>
                    <h4 style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Examples</h4>
                    {samples.map((s, i) => (
                      <div key={i} style={{ marginBottom: 12, padding: 12, background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 'var(--radius-md)' }}>
                        <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 2 }}>Example {i + 1}</div>
                        <IOBlock label="Input" value={s.input} />
                        <IOBlock label="Expected" value={s.expected} />
                      </div>
                    ))}
                  </div>
                )}

                {/* Related Topics */}
                <div style={{ marginBottom: 24 }}>
                  <h4 style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Related Topics</h4>
                  <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                    {problem.related_topics?.map(topic => (
                      <span key={topic} style={{ padding: '4px 10px', background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 100, fontSize: 11, color: 'var(--text-secondary)' }}>
                        {topic}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Companies Section with Premium Lock */}
                <div style={{ marginBottom: 24, padding: 16, background: 'var(--bg-active)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-light)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12 }}>
                    <h4 style={{ fontSize: 12, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Target Companies</h4>
                    {problem.is_premium && <span style={{ fontSize: 11, color: 'var(--accent)' }}>🔒 Premium</span>}
                  </div>

                  <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', filter: problem.is_premium ? 'blur(3px)' : 'none', pointerEvents: problem.is_premium ? 'none' : 'auto' }}>
                    {problem.companies?.map(company => (
                      <span key={company} style={{ padding: '4px 12px', background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: 6, fontSize: 12, fontWeight: 500 }}>
                        {company}
                      </span>
                    ))}
                  </div>

                  {problem.is_premium && (
                    <div style={{ textAlign: 'center', marginTop: -20, position: 'relative', zIndex: 1 }}>
                      <button className="btn btn-ghost" style={{ fontSize: 11, color: 'var(--accent)', background: 'var(--bg-surface)' }}>
                        Unlock Company List
                      </button>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* ── Console tab (Run) ── */}
            {tab === 'console' && (
              <div className="fade-in">
                <div style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 6 }}>
                  Custom input (stdin) — leave empty to run the sample cases.
                </div>
                <textarea
                  value={customInput}
                  onChange={e => setCustomInput(e.target.value)}
                  placeholder="One JSON argument per line, e.g. [2,7,11,15]&#10;9"
                  spellCheck={false}
                  style={{ width: '100%', minHeight: 70, resize: 'vertical', padding: 10, background: 'var(--bg-base)', border: '1px solid var(--border)', borderRadius: 6, color: 'var(--text-primary)', fontFamily: 'var(--font-mono)', fontSize: 12, marginBottom: 12 }}
                />
                <button className="btn btn-ghost" onClick={handleRun} disabled={running || !problem.signature} style={{ marginBottom: 16 }}>
                  {running ? 'Running...' : '▷ Run'}
                </button>

                {runError && <div style={{ padding: 12, background: 'var(--red-dim)', color: 'var(--red)', borderRadius: 8, fontSize: 13 }}>{runError}</div>}

                {runResult?.compile_error && (
                  <div style={{ padding: 12, background: 'var(--amber-dim)', borderRadius: 8, marginBottom: 12 }}>
                    <div style={{ fontWeight: 700, color: 'var(--amber)', marginBottom: 6 }}>Compilation Error</div>
                    <pre style={{ ...mono, color: 'var(--text-secondary)' }}>{runResult.compile_error}</pre>
                  </div>
                )}

                {runResult?.results?.map((res, i) => {
                  const expected = res.expected;
                  const passed = res.passed;
                  const sColor = res.status === 'OK' ? 'var(--green)' : res.status === 'TLE' ? 'var(--amber)' : 'var(--red)';
                  return (
                    <div key={i} style={{ marginBottom: 12, padding: 12, background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 'var(--radius-md)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <span style={{ fontSize: 11, fontWeight: 600, color: 'var(--text-secondary)' }}>Case {i + 1}</span>
                        <span style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                          {passed != null && <span style={{ fontSize: 11, fontWeight: 700, color: passed ? 'var(--green)' : 'var(--red)' }}>{passed ? '✓ Passed' : '✗ Failed'}</span>}
                          <span style={{ fontSize: 11, color: sColor }}>{res.status}</span>
                        </span>
                      </div>
                      <IOBlock label="Input" value={res.input} />
                      <IOBlock label="Your Output" value={res.got} />
                      {expected != null && <IOBlock label="Expected" value={expected} color="var(--green)" />}
                    </div>
                  );
                })}

                {!running && !runResult && !runError && (
                  <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>Click Run to execute your code against the sample cases or your custom input.</p>
                )}
              </div>
            )}

            {/* ── Submissions tab ── */}
            {tab === 'submissions' && (
              <div className="fade-in">
                {submitError && <div style={{ padding: 12, background: 'var(--red-dim)', color: 'var(--red)', borderRadius: 8, marginBottom: 16, fontSize: 13 }}>{submitError}</div>}
                {latestResult && (
                  <div style={{ padding: 16, background: STATUS_META[latestResult.status]?.bg, borderRadius: 8, marginBottom: 16 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <div style={{ fontWeight: 700, color: STATUS_META[latestResult.status]?.color }}>
                        {STATUS_META[latestResult.status]?.label}
                      </div>
                      {latestResult.execution_time != null && (
                        <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>{Math.round(latestResult.execution_time * 1000)} ms</span>
                      )}
                    </div>

                    {/* Compilation error detail */}
                    {latestResult.status === 'CE' && latestResult.detail?.error && (
                      <pre style={{ ...mono, color: 'var(--text-secondary)', marginTop: 10 }}>{latestResult.detail.error}</pre>
                    )}

                    {/* WA / RE / TLE detail */}
                    {['WA', 'RE', 'TLE'].includes(latestResult.status) && latestResult.detail && (
                      <div style={{ marginTop: 10 }}>
                        {latestResult.detail.case != null && (
                          <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                            Failed on test {latestResult.detail.case}/{latestResult.detail.total}
                          </div>
                        )}
                        {latestResult.detail.input != null && <IOBlock label="Input" value={latestResult.detail.input} />}
                        {latestResult.status === 'WA' && latestResult.detail.sample ? (
                          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
                            <IOBlock label="Expected" value={latestResult.detail.expected} color="var(--green)" />
                            <IOBlock label="Got" value={latestResult.detail.got} color="var(--red)" />
                          </div>
                        ) : (
                          latestResult.detail.got != null && <IOBlock label="Output" value={latestResult.detail.got} />
                        )}
                      </div>
                    )}
                  </div>
                )}

                {subsLoading && <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>Loading submissions...</p>}

                {allSubmissions.map(s => (
                  <div key={s.id} style={{ display: 'flex', justifyContent: 'space-between', padding: 10, background: 'var(--bg-elevated)', marginBottom: 6, borderRadius: 6 }}>
                    <span style={{ color: STATUS_META[s.status]?.color }}>{STATUS_META[s.status]?.label}</span>
                    <button className="btn btn-ghost" style={{ fontSize: 11 }} onClick={() => setViewingCode(s)}>View</button>
                  </div>
                ))}
              </div>
            )}

            {/* ── AI tab ── */}
            {tab === 'ai' && (
              <div className="fade-in">
                {aiError && <div style={{ padding: 12, background: 'var(--red-dim)', color: 'var(--red)', borderRadius: 8, marginBottom: 12, fontSize: 13 }}>{aiError}</div>}
                {aiResult && <div style={{ padding: 16, background: 'var(--bg-elevated)', borderRadius: 8, whiteSpace: 'pre-wrap' }}>{aiResult.review}</div>}
                {!aiResult && !aiError && <p>Click "AI Hint" to analyze your code.</p>}
              </div>
            )}
          </div>
        </div>

        {/* RIGHT PANEL: Monaco Editor */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden', background: '#1e1e1e' }}>
          <div style={{ padding: '8px 14px', background: '#252526', borderBottom: '1px solid #333', display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{ fontSize: 11, color: '#999', fontFamily: 'var(--font-mono)' }}>solution.{currentLang?.ext}</span>
          </div>

          <Suspense fallback={<p>Loading editor…</p>}>
          <Editor
            height="100%"
            theme="vs-dark"
            language={currentLang?.monaco || 'python'}
            value={code}
            onChange={value => setDrafts(prev => ({ ...prev, [lang]: value ?? '' }))}
            options={{
              fontSize: 14,
              minimap: { enabled: false },
              scrollBeyondLastLine: false,
              automaticLayout: true,
              tabSize: 4,
              padding: { top: 16 },
              fontFamily: 'var(--font-mono)',
            }}
          />
          </Suspense>

          <div style={{ padding: '5px 14px', background: '#252526', borderTop: '1px solid #333', display: 'flex', justifyContent: 'space-between', fontSize: 11, color: '#777' }}>
            <span>{currentLang?.label}</span>
            <span>Tab Size: 4</span>
          </div>
        </div>
      </div>
    </div>
  );
}
