import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { ArrowRight, Eye, EyeOff, Loader2 } from 'lucide-react';
import { AuthShowcasePanel } from '../components/auth/AuthShowcasePanel';
import { AuthLanguageBar } from '../components/auth/LanguageSelectorPopover';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { MagneticButton, PageTransition } from '../components/motion/MotionPrimitives';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();
  const { language, hasSelectedLanguage, t } = useLanguage();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const rawFrom = location.state?.from;
  const destination =
    rawFrom && rawFrom !== '/login' && rawFrom !== '/signup' ? rawFrom : '/projects';

  const authenticate = async (loginEmail, loginPassword) => {
    if (submitting) return;

    setError('');
    const trimmedEmail = loginEmail.trim();
    if (!trimmedEmail || !loginPassword) {
      setError(t('auth.login.errMissing'));
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)) {
      setError(t('auth.login.errEmail'));
      return;
    }

    setSubmitting(true);
    try {
      await login({
        email: trimmedEmail,
        password: loginPassword,
        remember_me: rememberMe,
        preferred_language: hasSelectedLanguage ? language : null,
      });
      navigate(destination, { replace: true });
    } catch (err) {
      setError(err?.message || t('auth.login.errInvalid'));
    } finally {
      setSubmitting(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    await authenticate(email, password);
  };

  const handleDemoLogin = async () => {
    await authenticate('demo@briefready.ai', 'Demo@1234');
  };

  return (
    <PageTransition>
      <div className="auth-split">
        <AuthShowcasePanel />

        {/* Right Form Canvas (Warm Cream) */}
        <div className="auth-form-canvas">
          <AuthLanguageBar />

          <div className="auth-form-card">
            <span className="eyebrow-label" style={{ marginBottom: '0.45rem' }}>
              {t('auth.login.eyebrow')}
            </span>
            <h1 className="font-display" style={{ fontSize: '1.85rem', letterSpacing: '-0.025em', margin: '0 0 0.35rem' }}>
              {t('auth.login.title')}
            </h1>
            <p style={{ margin: '0 0 1.5rem', color: 'var(--text-secondary)', fontSize: '0.94rem', lineHeight: 1.55 }}>
              {t('auth.login.subtitle')}
            </p>

            <ErrorBanner message={error} />

            <form onSubmit={handleSubmit} style={{ display: 'grid', gap: '1.15rem' }}>
              <div>
                <label htmlFor="login-email" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  {t('auth.login.email')}
                </label>
                <input
                  id="login-email"
                  type="email"
                  autoComplete="email"
                  className="input-field"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@studio.com"
                />
              </div>

              <div>
                <label htmlFor="login-password" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  {t('auth.login.password')}
                </label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="login-password"
                    type={showPassword ? 'text' : 'password'}
                    autoComplete="current-password"
                    className="input-field"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder={t('auth.login.passwordPlaceholder')}
                    style={{ paddingRight: '2.6rem' }}
                  />
                  <button
                    type="button"
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                    onClick={() => setShowPassword((v) => !v)}
                    style={{
                      position: 'absolute',
                      right: '0.65rem',
                      top: '50%',
                      transform: 'translateY(-50%)',
                      background: 'transparent',
                      border: 'none',
                      color: 'var(--text-muted)',
                      cursor: 'pointer',
                      padding: '0.2rem',
                      display: 'inline-flex',
                    }}
                  >
                    {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
              </div>

              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.86rem', color: 'var(--text-secondary)', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  style={{ accentColor: 'var(--accent-teal)' }}
                />
                <span>{t('auth.login.remember')}</span>
              </label>

              <MagneticButton type="submit" className="btn-primary" disabled={submitting} style={{ width: '100%', minHeight: '46px' }}>
                {submitting ? <Loader2 size={16} /> : null}
                {submitting ? t('auth.login.submitting') : t('auth.login.submit')}
                {!submitting && <ArrowRight size={15} />}
              </MagneticButton>

              <button
                type="button"
                className="btn-secondary"
                disabled={submitting}
                onClick={handleDemoLogin}
                style={{ width: '100%' }}
              >
                {submitting ? <Loader2 size={16} /> : null}
                {t('auth.login.demo')}
              </button>
            </form>

            <p style={{ margin: '1.5rem 0 0', fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
              {t('auth.login.noAccount')}{' '}
              <Link to="/signup" style={{ color: 'var(--accent-coral)', fontWeight: 600 }}>
                {t('auth.login.signupLink')}
              </Link>
            </p>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
