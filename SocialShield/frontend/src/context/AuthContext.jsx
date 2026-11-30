import React, { createContext, useContext, useState } from 'react';

const AuthContext = createContext(null);

function readStoredSession() {
  const token = localStorage.getItem('ss_token');
  const savedUser = localStorage.getItem('ss_user');
  if (token && savedUser) {
    try {
      const user = JSON.parse(savedUser);
      if (user && Number.isInteger(user.id) && typeof user.email === 'string') {
        return { token, user };
      }
    } catch {
      // Discard malformed session data and return to the sign-in page.
    }
  }
  localStorage.removeItem('ss_token');
  localStorage.removeItem('ss_user');
  return null;
}

export function AuthProvider({ children }) {
  const [session, setSession] = useState(readStoredSession);

  const login = (authData) => {
    localStorage.setItem('ss_token', authData.access_token);
    localStorage.setItem('ss_user',  JSON.stringify(authData.user));
    setSession({ token: authData.access_token, user: authData.user });
  };

  const logout = () => {
    localStorage.removeItem('ss_token');
    localStorage.removeItem('ss_user');
    setSession(null);
  };

  return (
    <AuthContext.Provider value={{ user: session?.user ?? null, token: session?.token ?? null, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
