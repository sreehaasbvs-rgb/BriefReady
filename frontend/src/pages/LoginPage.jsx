import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { ArrowRight, Eye, EyeOff, Loader2 } from 'lucide-react';
import { AuthShowcasePanel } from '../components/auth/AuthShowcasePanel';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { MagneticButton, PageTransition } from '../components/motion/MotionPrimitives';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const rawFrom = location.state?.from;
  const destination =
    rawFrom && rawFrom !== '/login' && rawFrom !== '/signup' ? rawFrom : '/projects';

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;

    setError('');
    const trimmedEmail = email.trim();
    if (!trimmedEmail || !password) {
      setError('Please enter both your email address and password.');
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)) {
      setError('Please enter a valid email address.');
      return;
    }

    setSubmitting(true);
    try {
      await login({ email: trimmedEmail, password, remember_me: rememberMe });
      navigate(destination, { replace: true });
    } catch (err) {
      setError(err?.message || 'Invalid email or password.');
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
          <div className="auth-form-card">
            <span className="eyebrow-label" style={{ marginBottom: '0.55rem' }}>
              FREELANCER WORKSPACE
            </span>
            <h1 className="font-display" style={{ fontSize: '1.9rem', letterSpacing: '-0.025em', margin: '0 0 0.4rem' }}>
              Welcome back
            </h1>
            <p style={{ margin: '0 0 1.65rem', color: 'var(--text-secondary)', fontSize: '0.94rem', lineHeight: 1.55 }}>
              Log in to access your project briefs, clarifications, and execution specs.
            </p>

            <ErrorBanner message={error} />

            <form onSubmit={handleSubmit} style={{ display: 'grid', gap: '1.15rem' }}>
              <div>
                <label htmlFor="login-email" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  Email address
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
                  Password
                </label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="login-password"
                    type={showPassword ? 'text' : 'password'}
                    autoComplete="current-password"
                    className="input-field"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your password"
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
                <span>Remember me for 30 days</span>
              </label>

              <MagneticButton type="submit" className="btn-primary" disabled={submitting} style={{ width: '100%', minHeight: '46px' }}>
                {submitting ? <Loader2 size={16} /> : null}
                {submitting ? 'Logging in...' : 'Log in'}
                {!submitting && <ArrowRight size={15} />}
              </MagneticButton>
            </form>

            <p style={{ margin: '1.5rem 0 0', fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
              Don’t have an account?{' '}
              <Link to="/signup" style={{ color: 'var(--accent-coral)', fontWeight: 600 }}>
                Sign up
              </Link>
            </p>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
