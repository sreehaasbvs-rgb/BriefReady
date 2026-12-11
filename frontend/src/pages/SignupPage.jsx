import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Check, Eye, EyeOff, Loader2, Sparkles } from 'lucide-react';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { MagneticButton, PageTransition } from '../components/motion/MotionPrimitives';
import { AuthBrandVisuals } from '../components/visuals/AmbientBackground';
import { useAuth } from '../context/AuthContext';

export default function SignupPage() {
  const navigate = useNavigate();
  const { signup } = useAuth();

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
      setError('Please enter your full name (at least 2 characters).');
      return;
    }
    if (!email.trim() || !email.includes('@')) {
      setError('Please enter a valid email address.');
      return;
    }
    if (password.length < 8) {
      setError('Password must be at least 8 characters long.');
      return;
    }
    if (password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    setSubmitting(true);
    try {
      await signup({
        full_name: fullName.trim(),
        email: email.trim(),
        password,
      });
      navigate('/projects', { replace: true });
    } catch (err) {
      setError(err.message || 'Unable to create account.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PageTransition>
      <div className="auth-split">
        {/* Left Brand Canvas with Abstract SVG & Layered UI Fragments */}
        <div
          style={{
            position: 'relative',
            background: 'var(--accent-teal)',
            color: '#FAF8F3',
            padding: '2.5rem clamp(1.5rem, 5vw, 4rem)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            overflow: 'hidden',
          }}
        >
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
              GET STARTED
            </span>
            <h2 className="font-display" style={{ fontSize: 'clamp(1.9rem, 3.4vw, 2.55rem)', lineHeight: 1.12, margin: '0.65rem 0 1.5rem' }}>
              Turn informal briefs into{' '}
              <span style={{ color: '#F5C5B6' }}>actionable</span>{' '}
              plans.
            </h2>

            <div style={{ display: 'grid', gap: '0.75rem' }}>
              <div
                style={{
                  padding: '0.95rem 1.1rem',
                  borderRadius: 'var(--radius-md)',
                  background: 'rgba(255, 255, 255, 0.09)',
                  border: '1px solid rgba(250, 248, 243, 0.18)',
                }}
              >
                <div className="font-mono" style={{ fontSize: '0.68rem', color: '#F5C5B6', marginBottom: '0.25rem' }}>
                  CLIENT CLARIFICATION
                </div>
                <div style={{ fontSize: '0.88rem', fontWeight: 500 }}>
                  Shareable public links with plain-English choices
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
                  <span>9-section developer execution blueprint</span>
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
          <div style={{ width: '100%', maxWidth: '420px' }}>
            <h1 className="font-display" style={{ fontSize: '2rem', margin: '0 0 0.35rem' }}>
              Create your account
            </h1>
            <p style={{ margin: '0 0 1.65rem', color: 'var(--text-secondary)', fontSize: '0.94rem' }}>
              Set up your freelancer workspace in under a minute.
            </p>

            <ErrorBanner message={error} />

            <form onSubmit={handleSubmit} style={{ display: 'grid', gap: '1.05rem' }}>
              <div>
                <label htmlFor="signup-name" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  Full name
                </label>
                <input
                  id="signup-name"
                  type="text"
                  autoComplete="name"
                  className="input-field"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Alex Rivera"
                />
              </div>

              <div>
                <label htmlFor="signup-email" style={{ display: 'block', fontSize: '0.84rem', fontWeight: 600, marginBottom: '0.4rem' }}>
                  Email address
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
                  Password
                </label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="signup-password"
                    type={showPassword ? 'text' : 'password'}
                    autoComplete="new-password"
                    className="input-field"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="At least 8 characters"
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
                  Confirm password
                </label>
                <input
                  id="signup-confirm"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  className="input-field"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  placeholder="Re-enter your password"
                />
              </div>

              <MagneticButton type="submit" className="btn-primary" disabled={submitting} style={{ width: '100%' }}>
                {submitting ? <Loader2 size={16} /> : null}
                {submitting ? 'Creating account...' : 'Create account'}
                {!submitting && <ArrowRight size={15} />}
              </MagneticButton>
            </form>

            <p style={{ margin: '1.5rem 0 0', fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
              Already have an account?{' '}
              <Link to="/login" style={{ color: 'var(--accent-teal)', fontWeight: 600 }}>
                Log in
              </Link>
            </p>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
