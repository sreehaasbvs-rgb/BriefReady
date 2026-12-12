import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Eye, EyeOff, Loader2 } from 'lucide-react';
import { AuthShowcasePanel } from '../components/auth/AuthShowcasePanel';
import { AuthLanguageBar } from '../components/auth/LanguageSelectorPopover';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { MagneticButton, PageTransition } from '../components/motion/MotionPrimitives';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function SignupPage() {
  const navigate = useNavigate();
  const { signup } = useAuth();
  const { language, t } = useLanguage();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;
    setError('');

    if (fullName.trim().length < 2) {
      setError(t('auth.signup.errName'));
      return;
    }
    if (!email.trim() || !email.includes('@')) {
      setError(t('auth.signup.errEmail'));
      return;
    }
    if (password.length < 8) {
      setError(t('auth.signup.errPasswordLen'));
      return;
    }
    if (password !== confirmPassword) {
      setError(t('auth.signup.errPasswordMatch'));
      return;
    }

    setSubmitting(true);
    try {
      await signup({
        full_name: fullName.trim(),
        email: email.trim(),
        password,
        preferred_language: language,
      });
      navigate('/projects', { replace: true });
    } catch (err) {
      setError(err.message || t('auth.signup.errGeneric'));
    } finally {
      setSubmitting(false);
    }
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
              {t('auth.signup.eyebrow')}
            </span>
            <h1 className="font-display" style={{ fontSize: '1.9rem', letterSpacing: '-0.025em', margin: '0 0 0.4rem' }}>
              {t('auth.signup.title')}
            </h1>
            <p style={{ margin: '0 0 1.55rem', color: 'var(--text-secondary)', fontSize: '0.94rem', lineHeight: 1.55 }}>
              {t('auth.signup.subtitle')}
            </p>

            <ErrorBanner message={error} />

            <form onSubmit={handleSubmit} style={{ display: 'grid', gap: '1.05rem' }}>
              <div>
                <label htmlFor="signup-name" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  {t('auth.signup.fullName')}
                </label>
                <input
                  id="signup-name"
                  type="text"
                  autoComplete="name"
                  className="input-field"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder={t('auth.signup.fullNamePlaceholder')}
                />
              </div>

              <div>
                <label htmlFor="signup-email" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  {t('auth.login.email')}
                </label>
                <input
                  id="signup-email"
                  type="email"
                  autoComplete="email"
                  className="input-field"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="alex@studio.com"
                />
              </div>

              <div>
                <label htmlFor="signup-password" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  {t('auth.login.password')}
                </label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="signup-password"
                    type={showPassword ? 'text' : 'password'}
                    autoComplete="new-password"
                    className="input-field"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder={t('auth.signup.passwordPlaceholder')}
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

              <div>
                <label htmlFor="signup-confirm" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  {t('auth.signup.confirmPassword')}
                </label>
                <input
                  id="signup-confirm"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  className="input-field"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder={t('auth.signup.confirmPlaceholder')}
                />
              </div>

              <MagneticButton type="submit" className="btn-primary" disabled={submitting} style={{ width: '100%', minHeight: '46px' }}>
                {submitting ? <Loader2 size={16} /> : null}
                {submitting ? t('auth.signup.submitting') : t('auth.signup.submit')}
                {!submitting && <ArrowRight size={15} />}
              </MagneticButton>
            </form>

            <p style={{ margin: '1.5rem 0 0', fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
              {t('auth.signup.hasAccount')}{' '}
              <Link to="/login" style={{ color: 'var(--accent-teal)', fontWeight: 600 }}>
                {t('auth.signup.loginLink')}
              </Link>
            </p>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
