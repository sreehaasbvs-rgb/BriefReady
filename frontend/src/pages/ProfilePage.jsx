import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Check, Loader2, LogOut } from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { PageTransition } from '../components/motion/MotionPrimitives';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { SUPPORTED_LANGUAGES } from '../i18n/languages';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

export default function ProfilePage() {
  const { user, setUser, logout } = useAuth();
  const { language, setLanguage, t } = useLanguage();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [selectedLang, setSelectedLang] = useState(user?.preferred_language || language || 'en');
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
      const updated = await api.updateMe({
        full_name: fullName.trim(),
        preferred_language: selectedLang,
      });
      setUser(updated);
      setLanguage(selectedLang, { markSelected: true });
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
          <span className="eyebrow-label">
            {t('profile.eyebrow')}
          </span>
          <h1 className="font-display" style={{ fontSize: 'var(--text-h1)', margin: '0.3rem 0 1.5rem' }}>
            {t('profile.title')}
          </h1>

          <ErrorBanner message={error} />

          <form onSubmit={handleSave} className="surface-elevated" style={{ padding: 'clamp(1.15rem, 3vw, 1.75rem)', marginBottom: '1.5rem' }}>
            <div style={{ display: 'grid', gap: '1.1rem', maxWidth: '460px' }}>
              <div>
                <label htmlFor="profile-name" style={{ display: 'block', fontSize: '0.86rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  {t('profile.fullName')}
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
                  {t('profile.email')}
                </label>
                <input
                  type="text"
                  disabled
                  className="input-field"
                  value={user?.email || ''}
                  style={{ background: 'var(--bg-subtle)', color: 'var(--text-muted)' }}
                />
              </div>

              <div>
                <label htmlFor="profile-language" style={{ display: 'block', fontSize: '0.86rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  {t('profile.language')}
                </label>
                <select
                  id="profile-language"
                  className="input-field"
                  value={selectedLang}
                  onChange={(e) => setSelectedLang(e.target.value)}
                >
                  {SUPPORTED_LANGUAGES.map((l) => (
                    <option key={l.code} value={l.code}>
                      {l.nativeName} ({l.englishName})
                    </option>
                  ))}
                </select>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <button type="submit" className="btn-primary" disabled={saving}>
                  {saving ? <Loader2 size={15} /> : saved ? <Check size={15} /> : null}
                  {saving ? t('profile.saving') : saved ? t('profile.saved') : t('profile.save')}
                </button>
              </div>
            </div>
          </form>

          <div className="surface-panel" style={{ padding: '1.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <strong style={{ fontSize: '0.96rem' }}>{t('profile.signOutTitle')}</strong>
              <p style={{ margin: '0.2rem 0 0', fontSize: '0.86rem', color: 'var(--text-secondary)' }}>
                {t('profile.signOutDesc')}
              </p>
            </div>
            <button type="button" className="btn-secondary" onClick={handleLogout}>
              <LogOut size={15} />
              {t('nav.logout')}
            </button>
          </div>
        </div>
      </PageTransition>
    </WorkspaceLayout>
  );
}
