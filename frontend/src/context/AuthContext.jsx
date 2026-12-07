import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';
import { apiRequest, getWsBase } from '../services/api';
import { playSeverityAlertSound, showBrowserNotification } from '../utils/soundAlerts';

const AuthContext = createContext(null);

const PARENT_TOKEN_KEY = 'sentinelkid_parent_token';
const CHILD_TOKEN_KEY = 'sentinelkid_child_token';
const ACTIVE_CHILD_KEY = 'sentinelkid_active_child_id';

export function AuthProvider({ children }) {
  const [parentToken, setParentToken] = useState(() => localStorage.getItem(PARENT_TOKEN_KEY));
  const [childToken, setChildToken] = useState(() => localStorage.getItem(CHILD_TOKEN_KEY));
  const [parent, setParent] = useState(null);
  const [childrenList, setChildrenList] = useState([]);
  const [activeChildId, setActiveChildId] = useState(() => localStorage.getItem(ACTIVE_CHILD_KEY) || '');
  const [loading, setLoading] = useState(Boolean(localStorage.getItem(PARENT_TOKEN_KEY)));
  const [wsConnected, setWsConnected] = useState(false);
  const [liveAlerts, setLiveAlerts] = useState([]);
  const wsRef = useRef(null);

  const refreshParentData = useCallback(async (tokenOverride) => {
    const tok = tokenOverride || parentToken;
    if (!tok) {
      setParent(null);
      setChildrenList([]);
      setLoading(false);
      return;
    }
    try {
      const [me, kids] = await Promise.all([
        apiRequest('/api/auth/me', { token: tok }),
        apiRequest('/api/children', { token: tok }),
      ]);
      setParent(me);
      setChildrenList(kids);
      if (kids.length > 0) {
        const stored = localStorage.getItem(ACTIVE_CHILD_KEY);
        const match = kids.find((k) => k.id === stored) || kids[0];
        setActiveChildId(match.id);
        localStorage.setItem(ACTIVE_CHILD_KEY, match.id);
      } else {
        setActiveChildId('');
        localStorage.removeItem(ACTIVE_CHILD_KEY);
        localStorage.removeItem(CHILD_TOKEN_KEY);
        setChildToken(null);
      }
    } catch {
      localStorage.removeItem(PARENT_TOKEN_KEY);
      localStorage.removeItem(CHILD_TOKEN_KEY);
      localStorage.removeItem(ACTIVE_CHILD_KEY);
      setParentToken(null);
      setChildToken(null);
      setActiveChildId('');
      setParent(null);
      setChildrenList([]);
    } finally {
      setLoading(false);
    }
  }, [parentToken]);

  useEffect(() => {
    refreshParentData();
  }, [refreshParentData]);

  // Real-time parent WebSocket connection
  useEffect(() => {
    if (!parentToken) {
      setWsConnected(false);
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
      return undefined;
    }

    let closedByUser = false;
    let reconnectTimer = null;

    function connect() {
      const ws = new WebSocket(`${getWsBase()}/ws/parent?token=${encodeURIComponent(parentToken)}`);
      wsRef.current = ws;

      ws.onopen = () => {
        setWsConnected(true);
      };

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);
          if (msg.type === 'safety_alert' && msg.alert) {
            setLiveAlerts((prev) => [msg.alert, ...prev.filter((a) => a.id !== msg.alert.id)].slice(0, 30));
            playSeverityAlertSound(msg.sound_type);
            showBrowserNotification(
              msg.notification?.title || `${msg.alert.severity} Safety Alert`,
              msg.notification?.message || msg.alert.explanation
            );
          } else if (msg.type === 'system_notification' && msg.notification) {
            playSeverityAlertSound(msg.sound_type);
            showBrowserNotification(msg.notification.title, msg.notification.message);
          }
        } catch {
          // Ignore malformed WS frames
        }
      };

      ws.onclose = () => {
        setWsConnected(false);
        if (!closedByUser) {
          reconnectTimer = setTimeout(connect, 4000);
        }
      };
    }

    connect();
    const pingInterval = setInterval(() => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send('ping');
      }
    }, 25000);

    return () => {
      closedByUser = true;
      clearInterval(pingInterval);
      if (reconnectTimer) clearTimeout(reconnectTimer);
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [parentToken]);

  const login = async (email, password) => {
    const data = await apiRequest('/api/auth/login', {
      method: 'POST',
      body: { email, password },
    });
    localStorage.removeItem(CHILD_TOKEN_KEY);
    localStorage.removeItem(ACTIVE_CHILD_KEY);
    setChildToken(null);
    setActiveChildId('');
    localStorage.setItem(PARENT_TOKEN_KEY, data.access_token);
    setParentToken(data.access_token);
    setParent(data.parent);
    await refreshParentData(data.access_token);
    return data;
  };

  const register = async ({ email, full_name, password, consent_accepted }) => {
    const data = await apiRequest('/api/auth/register', {
      method: 'POST',
      body: { email, full_name, password, consent_accepted },
    });
    localStorage.removeItem(CHILD_TOKEN_KEY);
    localStorage.removeItem(ACTIVE_CHILD_KEY);
    setChildToken(null);
    setActiveChildId('');
    localStorage.setItem(PARENT_TOKEN_KEY, data.access_token);
    setParentToken(data.access_token);
    setParent(data.parent);
    await refreshParentData(data.access_token);
    return data;
  };

  const enterChildSession = async (childId) => {
    const data = await apiRequest('/api/auth/child-session', {
      method: 'POST',
      token: parentToken,
      body: { child_id: childId },
    });
    localStorage.setItem(CHILD_TOKEN_KEY, data.access_token);
    setChildToken(data.access_token);
    return data;
  };

  const selectActiveChild = (childId) => {
    setActiveChildId(childId);
    localStorage.setItem(ACTIVE_CHILD_KEY, childId);
  };

  const logout = () => {
    localStorage.removeItem(PARENT_TOKEN_KEY);
    localStorage.removeItem(CHILD_TOKEN_KEY);
    localStorage.removeItem(ACTIVE_CHILD_KEY);
    setParentToken(null);
    setChildToken(null);
    setParent(null);
    setChildrenList([]);
    setLiveAlerts([]);
  };

  return (
    <AuthContext.Provider
      value={{
        parentToken,
        childToken,
        parent,
        childrenList,
        activeChildId,
        selectActiveChild,
        loading,
        wsConnected,
        liveAlerts,
        login,
        register,
        logout,
        enterChildSession,
        refreshParentData,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
