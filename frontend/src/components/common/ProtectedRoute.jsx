import { Navigate, useLocation } from 'react-router-dom';
import { BrandedLoader } from './BrandedLoader';
import { useAuth } from '../../context/AuthContext';

export function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return <BrandedLoader label="Verifying session..." />;
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  return children;
}

export function PublicOnlyRoute({ children }) {
  const { user, loading } = useAuth();

  if (loading) {
    return <BrandedLoader label="Verifying session..." />;
  }

  if (user) {
    return <Navigate to="/projects" replace />;
  }

  return children;
}
