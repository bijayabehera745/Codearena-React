import { useState, useEffect, useRef, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth, API } from '../context/auth';
import AuthModal from './AuthModal';
import CodeArenaLogo from '../../public/Logo';

const diffLabel = { E: 'Easy', M: 'Medium', H: 'Hard' };
const diffClass = { E: 'badge-easy', M: 'badge-medium', H: 'badge-hard' };
const COMMON_COMPANIES = ["Google", "Amazon", "Microsoft", "Facebook", "Apple", "Netflix", "Adobe", "Uber"];

export default function ProblemList() {
  const { user, logout, loading: authLoading, authFetch } = useAuth();
  const navigate = useNavigate();

  const [progress, setProgress] = useState(null);
  const [problems, setProblems] = useState([]);
  const [count, setCount] = useState(0);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [diffFilter, setDiffFilter] = useState('ALL');
  const [companyFilter, setCompanyFilter] = useState('');
  const [search, setSearch] = useState('');
  const [showAuth, setShowAuth] = useState(false);
  const observer = useRef();
  const userId = user?.id;
  const solved = userId && progress?.userId === userId ? progress.solved : [];
  const solvedSet = new Set(solved);
  const attemptedSet = new Set(userId && progress?.userId === userId ? progress.attempted : []);

  const lastElementRef = useCallback(node => {
    observer.current?.disconnect();
    if (!node || loading || !hasMore || error) return;
    const nextPage = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      nextPage.disconnect();
      setLoading(true);
      setPage(previous => previous + 1);
    });
    observer.current = nextPage;
    nextPage.observe(node);
  }, [loading, hasMore, error]);

  useEffect(() => {
    if (!userId) return;
    let active = true;
    authFetch(`${API}/me/solved/`)
      .then(r => r.ok ? r.json() : Promise.reject())
      .then(data => { if (active) setProgress({ ...data, userId }); })
      .catch(() => {});
    return () => { active = false; };
  }, [userId, authFetch]);

  const changeFilter = (setter, value) => {
    setter(value);
    setProblems([]);
    setCount(0);
    setPage(1);
    setHasMore(true);
    setError(null);
    setLoading(true);
  };

  useEffect(() => {
    const controller = new AbortController();
    const query = new URLSearchParams({ page, difficulty: diffFilter, company: companyFilter, search });
    fetch(`${API}/problems/?${query}`, { signal: controller.signal })
      .then(r => r.ok ? r.json() : Promise.reject())
      .then(data => {
        if (controller.signal.aborted) return;
        setProblems(prev => page === 1 ? data.results : [...prev, ...data.results]);
        setCount(data.count);
        setHasMore(Boolean(data.next));
        setLoading(false);
      })
      .catch(() => {
        if (controller.signal.aborted) return;
        setError('Failed to load problems. Check your backend connection.');
        setLoading(false);
      });
    return () => controller.abort();
  }, [page, diffFilter, companyFilter, search]);

  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg-base)' }}>
      {showAuth && <AuthModal onClose={() => setShowAuth(false)} />}

      {/* ── Header ── */}
      <header style={{
        borderBottom: '1px solid var(--border)',
        background: 'var(--bg-surface)',
        padding: '0 32px',
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        height: 56, position: 'sticky', top: 0, zIndex: 100,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <CodeArenaLogo size={32} />
          <span style={{ fontFamily: 'var(--font-head)', fontWeight: 700, fontSize: 18 }}>
            CodeArena
          </span>
        </div>

        {!authLoading && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            {user ? (
              <>
                <div style={{ display: 'flex', alignItems: 'center', gap: 5, padding: '4px 10px', background: 'var(--green-dim)', border: '1px solid rgba(61,214,140,0.25)', borderRadius: 100, fontSize: 12, color: 'var(--green)' }}>
                  ✓ {solved.length} solved
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 5, padding: '4px 10px', background: 'var(--accent-dim)', border: '1px solid rgba(124,106,245,0.25)', borderRadius: 100, fontSize: 12, color: 'var(--accent)' }}>
                  ✨ {user.ai_debugs_remaining} hints
                </div>
                <button className="btn btn-ghost" style={{ fontSize: 12 }} onClick={logout}>Sign Out</button>
              </>
            ) : (
              <button className="btn btn-primary" style={{ fontSize: 13 }} onClick={() => setShowAuth(true)}>Sign In</button>
            )}
          </div>
        )}
      </header>

      <main style={{ maxWidth: 1000, margin: '0 auto', padding: '40px 24px' }}>
        <div className="fade-in" style={{ marginBottom: 40 }}>
          <h1 style={{ fontSize: 42, fontWeight: 800, marginBottom: 10, background: 'linear-gradient(135deg, var(--text-primary) 40%, var(--accent))', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', padding: '6px 4px' }}>
            Ace the Interview.
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>
            {count.toLocaleString()} questions from top tech companies.
          </p>
        </div>

        {/* Filter Bar */}
        <div style={{ display: 'flex', gap: 12, marginBottom: 32, flexWrap: 'wrap', alignItems: 'center', background: 'var(--bg-surface)', padding: '16px', borderRadius: 'var(--radius-lg)', border: '1px solid var(--border)' }}>
          <div style={{ position: 'relative', flex: '1 1 250px' }}>
            <input type="text" placeholder="Search by title..." value={search} onChange={e => changeFilter(setSearch, e.target.value)}
              style={{ width: '100%', padding: '10px 12px 10px 32px', background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8, color: 'var(--text-primary)', fontSize: 13 }}
            />
            <span style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)' }}>🔍</span>
          </div>

          <div style={{ display: 'flex', background: 'var(--bg-elevated)', padding: 4, borderRadius: 8 }}>
            {['ALL', 'E', 'M', 'H'].map(d => (
              <button key={d} onClick={() => { if (d !== diffFilter) changeFilter(setDiffFilter, d); }} style={{ border: 'none', background: diffFilter === d ? 'var(--bg-surface)' : 'transparent', color: diffFilter === d ? 'var(--accent)' : 'var(--text-muted)', padding: '6px 12px', borderRadius: 6, fontSize: 12, cursor: 'pointer' }}>
                {d === 'ALL' ? 'All' : diffLabel[d]}
              </button>
            ))}
          </div>

          <select value={companyFilter} onChange={e => changeFilter(setCompanyFilter, e.target.value)}
            style={{ padding: '8px 12px', background: 'var(--bg-elevated)', border: '1px solid var(--border)', borderRadius: 8, color: 'var(--text-primary)', fontSize: 13 }}>
            <option value="">All Companies</option>
            {COMMON_COMPANIES.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>

        {/* Problem List */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {problems.map((p, i) => {
            const isLast = problems.length === i + 1;
            const isSolved = solvedSet.has(p.id);
            const isAttempted = !isSolved && attemptedSet.has(p.id);
            return (
              <div
                key={`${p.id}-${i}`}
                ref={isLast ? lastElementRef : null}
                className="problem-card"
                onClick={() => navigate(`/problems/${p.slug || p.id}`)}
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'auto 1fr auto',
                  gap: 14,
                  alignItems: 'center',
                  padding: '20px',
                  background: 'var(--bg-surface)',
                  border: '1px solid var(--border)',
                  borderRadius: 'var(--radius-lg)',
                  cursor: 'pointer'
                }}
              >
                <span title={isSolved ? 'Solved' : isAttempted ? 'Attempted' : ''} style={{ width: 18, textAlign: 'center', fontSize: 14, color: isSolved ? 'var(--green)' : 'var(--text-muted)' }}>
                  {isSolved ? '✓' : isAttempted ? '•' : ''}
                </span>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                    {p.is_premium && <span style={{ color: '#FFA116', fontSize: 12 }}>💎</span>}
                    <span style={{ fontSize: 16, fontWeight: 600 }}>{p.title}</span>
                    {p.asked_by_faang && <span style={{ fontSize: 10, background: 'var(--accent-dim)', color: 'var(--accent)', padding: '2px 6px', borderRadius: 4 }}>FAANG</span>}
                  </div>
                  <div style={{ display: 'flex', gap: 8 }}>
                    {p.related_topics?.slice(0, 3).map(t => (
                      <span key={t} style={{ fontSize: 11, color: 'var(--text-muted)', background: 'var(--bg-elevated)', padding: '2px 6px', borderRadius: 4 }}>{t}</span>
                    ))}
                    {p.companies?.length > 0 && <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>💼 {p.companies[0]}</span>}
                  </div>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <div className={`badge ${diffClass[p.difficulty]}`}>{diffLabel[p.difficulty]}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 4 }}>{p.acceptance_rate}% Acc.</div>
                </div>
              </div>
            );
          })}
        </div>

        {loading && (
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <div className="spinner" style={{ margin: '0 auto' }} />
            <p style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 10 }}>Loading more problems...</p>
          </div>
        )}

        {error && <div style={{ color: 'var(--red)', textAlign: 'center', padding: 20 }}>{error}</div>}

        {!hasMore && problems.length > 0 && (
          <div style={{ textAlign: 'center', padding: '40px 0', color: 'var(--text-muted)', fontSize: 13 }}>
            You've reached the end of the collection.
          </div>
        )}
      </main>
    </div>
  );
}