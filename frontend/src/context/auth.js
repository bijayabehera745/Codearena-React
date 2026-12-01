import { createContext, useContext } from 'react';

export const API = (import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '');
export const AuthContext = createContext(null);

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used inside AuthProvider');
  return context;
}
