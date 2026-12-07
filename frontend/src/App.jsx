import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import ChildDashboard from './dashboards/ChildDashboard';
import ParentDashboard from './dashboards/ParentDashboard';
import AlertDetailPage from './pages/AlertDetailPage';
import AnalyticsPage from './pages/AnalyticsPage';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import RoleSelectPage from './pages/RoleSelectPage';
import SettingsPage from './pages/SettingsPage';

function RequireParent({ children }) {
  const { parentToken, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen bg-bg-base flex items-center justify-center text-sm text-ink-secondary">
        Loading SentinelKid session...
      </div>
    );
  }
  if (!parentToken) return <Navigate to="/login" replace />;
  return children;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route
            path="/roles"
            element={
              <RequireParent>
                <RoleSelectPage />
              </RequireParent>
            }
          />
          <Route
            path="/parent"
            element={
              <RequireParent>
                <ParentDashboard />
              </RequireParent>
            }
          />
          <Route
            path="/parent/alerts/:alertId"
            element={
              <RequireParent>
                <AlertDetailPage />
              </RequireParent>
            }
          />
          <Route
            path="/parent/analytics"
            element={
              <RequireParent>
                <AnalyticsPage />
              </RequireParent>
            }
          />
          <Route
            path="/parent/settings"
            element={
              <RequireParent>
                <SettingsPage />
              </RequireParent>
            }
          />
          <Route path="/child" element={<ChildDashboard />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
