import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { ArrowRight, Check, Eye, EyeOff, Loader2, Sparkles } from 'lucide-react';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { MagneticButton, PageTransition } from '../components/motion/MotionPrimitives';
import { AuthBrandVisuals } from '../components/visuals/AmbientBackground';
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

  const authenticate = async (loginEmail, loginPassword) => {
    if (submitting) return;

    setError('');
    const trimmedEmail = loginEmail.trim();
    if (!trimmedEmail || !loginPassword) {
      setError('Please enter both your email address and password.');
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)) {
      setError('Please enter a valid email address.');
      return;
    }

    setSubmitting(true);
    try {
      await login({ email: trimmedEmail, password: loginPassword, remember_me: rememberMe });
      navigate(destination, { replace: true });
    } catch (err) {
      setError(err?.message || 'Invalid email or password.');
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
        {/* Left Brand Canvas with Abstract SVG & Layered UI Fragments */}
        <div className="auth-brand-panel">
          <AuthBrandVisuals />

          <Link to="/" style={{ position: 'relative', zIndex: 1, display: 'inline-flex', alignItems: 'center', gap: '0.6rem' }}>
            <span
              style={{
                width: 30,
                height: 30,
                borderRadius: 'var(--radius-sm)',
                background: 'var(--accent-coral)',
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#FFFFFF',
              }}
            >
              <Sparkles size={15} />
            </span>
            <span className="font-display" style={{ fontSize: '1.25rem', color: '#FAF8F3' }}>
              BriefReady
            </span>
          </Link>

          <div style={{ position: 'relative', zIndex: 1, maxWidth: '440px', margin: '2.5rem 0' }}>
            <span className="font-mono" style={{ fontSize: '0.72rem', opacity: 0.78 }}>
              FREELANCER WORKSPACE
            </span>
            <h2 className="font-display" style={{ fontSize: 'clamp(1.9rem, 3.4vw, 2.55rem)', lineHeight: 1.12, margin: '0.65rem 0 1.5rem' }}>
              Every project starts with{' '}
              <span style={{ color: '#F5C5B6' }}>shared clarity</span>.
            </h2>

            {/* Layered Translucent Product UI Fragments */}
            <div className="auth-brand-cards">
              <div
                style={{
                  padding: '0.95rem 1.1rem',
                  borderRadius: 'var(--radius-md)',
                  background: 'rgba(255, 255, 255, 0.09)',
                  border: '1px solid rgba(250, 248, 243, 0.18)',
                }}
              >
                <div className="font-mono" style={{ fontSize: '0.68rem', color: '#F5C5B6', marginBottom: '0.25rem' }}>
                  EVIDENCE VERIFIED
                </div>
                <div style={{ fontSize: '0.88rem', fontWeight: 500 }}>
                  “Users must register with email” → Confirmed Functional
                </div>
              </div>

              <div
                style={{
                  padding: '0.95rem 1.1rem',
                  borderRadius: 'var(--radius-md)',
                  background: 'rgba(255, 255, 255, 0.06)',
                  border: '1px solid rgba(250, 248, 243, 0.14)',
                  marginLeft: '1.25rem',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', fontSize: '0.86rem' }}>
                  <Check size={14} color="var(--accent-coral)" />
                  <span>Zero-login client clarification forms ready</span>
                </div>
              </div>
            </div>
          </div>

          <div className="font-mono" style={{ position: 'relative', zIndex: 1, fontSize: '0.72rem', opacity: 0.65 }}>
            BriefReady · AI Requirement Intelligence
          </div>
        </div>

        {/* Right Form Canvas (Warm Cream) */}
        <div
          style={{
            background: 'var(--bg-canvas)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '2.5rem 1.5rem',
          }}
        >
          <div style={{ width: '100%', maxWidth: '400px' }}>
            <h1 className="font-display" style={{ fontSize: '2rem', margin: '0 0 0.35rem' }}>
              Welcome back
            </h1>
            <p style={{ margin: '0 0 1.75rem', color: 'var(--text-secondary)', fontSize: '0.94rem' }}>
              Log in to access your project briefs and client clarifications.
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

              <MagneticButton type="submit" className="btn-primary" disabled={submitting} style={{ width: '100%' }}>
                {submitting ? <Loader2 size={16} /> : null}
                {submitting ? 'Logging in...' : 'Log in'}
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
                Continue with Live Demo Account
              </button>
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
