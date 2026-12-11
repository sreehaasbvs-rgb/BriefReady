import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Check, Loader2, LogOut } from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { PageTransition } from '../components/motion/MotionPrimitives';
import { useAuth } from '../context/AuthContext';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

export default function ProfilePage() {
  const { user, setUser, logout } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  const handleSave = async (e) => {
    e.preventDefault();
    setError('');
    setSaved(false);
    if (fullName.trim().length < 2) {
      setError('Full name must be at least 2 characters.');
      return;
    }
    setSaving(true);
    try {
      const updated = await api.updateMe(fullName.trim());
      setUser(updated);
      setSaved(true);
    } catch (err) {
      setError(err.message || 'Failed to update profile.');
    } finally {
      setSaving(false);
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div className="container-narrow">
          <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--accent-primary)' }}>
            ACCOUNT SETTINGS
          </span>
          <h1 className="font-display" style={{ fontSize: '2rem', margin: '0.3rem 0 1.5rem' }}>
            Profile & Session
          </h1>

          <ErrorBanner message={error} />

          <form onSubmit={handleSave} className="surface-elevated" style={{ padding: 'clamp(1.15rem, 3vw, 1.75rem)', marginBottom: '1.5rem' }}>
            <div style={{ display: 'grid', gap: '1.1rem', maxWidth: '460px' }}>
              <div>
                <label htmlFor="profile-name" style={{ display: 'block', fontSize: '0.86rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  Full name
                </label>
                <input
                  id="profile-name"
                  type="text"
                  className="input-field"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '0.86rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  Email address
                </label>
                <input
                  type="text"
                  disabled
                  className="input-field"
                  value={user?.email || ''}
                  style={{ background: 'var(--bg-subtle)', color: 'var(--text-muted)' }}
                />
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <button type="submit" className="btn-primary" disabled={saving}>
                  {saving ? <Loader2 size={15} /> : saved ? <Check size={15} /> : null}
                  {saving ? 'Saving...' : saved ? 'Saved' : 'Save Changes'}
                </button>
              </div>
            </div>
          </form>

          <div className="surface-panel" style={{ padding: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <strong style={{ fontSize: '0.96rem' }}>Sign out</strong>
              <p style={{ margin: '0.2rem 0 0', fontSize: '0.86rem', color: 'var(--text-secondary)' }}>
                Revoke your current session token on this device.
              </p>
            </div>
            <button type="button" className="btn-secondary" onClick={handleLogout}>
              <LogOut size={15} />
              Log out
            </button>
          </div>
        </div>
      </PageTransition>
    </WorkspaceLayout>
  );
}
