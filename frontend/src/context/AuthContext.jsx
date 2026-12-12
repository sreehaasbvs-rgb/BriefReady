import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { api, getStoredToken, setStoredToken } from '../api/client';
import { useLanguage } from './LanguageContext';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const { setLanguage } = useLanguage();
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(() => Boolean(getStoredToken()));

  const refreshUser = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await api.getMe();
      if (me && me.id) {
        setUser(me);
        if (me.preferred_language) {
          setLanguage(me.preferred_language, { markSelected: false });
        }
      } else {
        setStoredToken(null);
        setUser(null);
      }
    } catch {
      setStoredToken(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, [setLanguage]);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const login = async (credentials) => {
    const res = await api.login(credentials);
    if (!res?.access_token || !res?.user) {
      throw new Error('Unexpected authentication response from server.');
    }
    setStoredToken(res.access_token, {
      rememberMe: Boolean(credentials?.remember_me),
      expiresAt: res.expires_at || null,
    });
    setUser(res.user);
    if (res.user.preferred_language) {
      setLanguage(res.user.preferred_language, { markSelected: false });
    }
    return res.user;
  };

  const signup = async (payload) => {
    const res = await api.signup(payload);
    if (!res?.access_token || !res?.user) {
      throw new Error('Unexpected signup response from server.');
    }
    setStoredToken(res.access_token, {
      rememberMe: false,
      expiresAt: res.expires_at || null,
    });
    setUser(res.user);
    if (res.user.preferred_language) {
      setLanguage(res.user.preferred_language, { markSelected: false });
    }
    return res.user;
  };

  const logout = async () => {
    try {
      await api.logout();
    } catch {
      // Clear local session regardless
    } finally {
      setStoredToken(null);
      localStorage.removeItem('briefready_active_project_id');
      localStorage.removeItem('briefready_recent_projects');
      setUser(null);
    }
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, signup, logout, setUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used inside AuthProvider');
  }
  return ctx;
}
