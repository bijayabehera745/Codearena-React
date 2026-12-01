import { useCallback, useEffect, useRef, useState } from 'react';
import { API, AuthContext } from './auth';

const storageKey = 'refresh_token';
const jsonHeaders = { 'Content-Type': 'application/json' };

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(() => Boolean(localStorage.getItem(storageKey)));
  const access = useRef(null);
  const pending = useRef(null);
  const generation = useRef(0);

  const refresh = useCallback(() => {
    if (pending.current) return pending.current;
    const epoch = generation.current;
    const rotate = async () => {
      const token = localStorage.getItem(storageKey);
      if (!token || generation.current !== epoch) return null;
      const r = await fetch(`${API}/auth/refresh/`, {
        method: 'POST', headers: jsonHeaders, body: JSON.stringify({ refresh: token }),
      });
      if (generation.current !== epoch || token !== localStorage.getItem(storageKey)) return null;
      if (!r.ok) {
        if (r.status === 401) {
          localStorage.removeItem(storageKey);
          access.current = null;
          setUser(null);
        }
        return null;
      }
      const data = await r.json();
      if (generation.current !== epoch || token !== localStorage.getItem(storageKey)) return null;
      if (data.refresh) localStorage.setItem(storageKey, data.refresh);
      access.current = data.access;
      return data.access;
    };
    // Rotation invalidates the old token. Share one request per tab and serialize
    // other tabs on browsers that support Web Locks.
    const job = navigator.locks ? navigator.locks.request('codearena-refresh', rotate) : rotate();
    pending.current = job;
    const clear = () => { if (pending.current === job) pending.current = null; };
    job.then(clear, clear);
    return job;
  }, []);

  useEffect(() => {
    let active = true;
    const epoch = generation.current;
    if (localStorage.getItem(storageKey)) {
      (async () => {
        const token = await refresh();
        if (!active || !token || epoch !== generation.current) return;
        const r = await fetch(`${API}/auth/me/`, { headers: { Authorization: `Bearer ${token}` } });
        if (r.ok) {
          const restored = await r.json();
          if (active && epoch === generation.current) setUser(restored);
        }
      })().catch(() => {}).finally(() => { if (active) setLoading(false); });
    }
    return () => { active = false; };
  }, [refresh]);

  const authFetch = useCallback(async (url, options = {}) => {
    const send = token => fetch(url, { ...options, headers: {
      ...jsonHeaders, ...options.headers, ...(token ? { Authorization: `Bearer ${token}` } : {}),
    } });
    const initial = access.current;
    const epoch = generation.current;
    const response = await send(initial);
    if (response.status !== 401 || epoch !== generation.current) return response;
    const token = access.current !== initial ? access.current : await refresh();
    return token && epoch === generation.current ? send(token) : response;
  }, [refresh]);

  const signIn = async (path, fields) => {
    const r = await fetch(`${API}/auth/${path}/`, {
      method: 'POST', headers: jsonHeaders, body: JSON.stringify(fields),
    });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || 'Sign-in failed.');
    generation.current++;
    pending.current = null;
    access.current = data.access;
    localStorage.setItem(storageKey, data.refresh);
    setUser(data.user);
    setLoading(false);
  };
  const login = (username, password) => signIn('login', { username, password });
  const register = (username, email, password) => signIn('register', { username, email, password });

  const logout = () => {
    const token = localStorage.getItem(storageKey);
    if (token && access.current) {
      fetch(`${API}/auth/logout/`, { method: 'POST',
        headers: { ...jsonHeaders, Authorization: `Bearer ${access.current}` },
        body: JSON.stringify({ refresh: token }),
      }).catch(() => {});
    }
    generation.current++;
    pending.current = null;
    access.current = null;
    localStorage.removeItem(storageKey);
    setUser(null);
    setLoading(false);
  };
  const setQuota = remaining => setUser(prev => prev && { ...prev, ai_debugs_remaining: remaining });

  return <AuthContext.Provider value={{ user, loading, login, register, logout, authFetch, setQuota }}>
    {children}
  </AuthContext.Provider>;
}
