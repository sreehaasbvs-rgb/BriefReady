import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, ArrowRight, Check, Eye, EyeOff, Loader2, Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { useAuth } from '@/context/AuthContext';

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
      navigate('/workspace', { replace: true });
    } catch (err) {
      setError(
        err?.message ||
          'Unable to create account. Please check that the BriefReady backend at http://127.0.0.1:8000 is responsive.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen w-full bg-[#FAF8F3] text-[#30312E]">
      {/* Left Brand Panel (Deep Teal) */}
      <aside className="relative hidden w-1/2 flex-col justify-between overflow-hidden bg-[#0E5A54] p-10 text-white lg:flex">
        <svg
          aria-hidden="true"
          viewBox="0 0 800 900"
          fill="none"
          className="pointer-events-none absolute inset-0 h-full w-full opacity-20"
          preserveAspectRatio="none"
        >
          <path
            d="M-120 180 C 160 120, 420 340, 860 220"
            stroke="white"
            strokeWidth="1.2"
          />
          <path
            d="M-80 620 C 220 460, 520 760, 880 540"
            stroke="white"
            strokeWidth="1.2"
          />
          <circle cx="620" cy="180" r="240" stroke="white" strokeWidth="1" />
        </svg>

        <div className="relative z-10">
          <Link to="/" className="inline-flex items-center gap-2.5">
            <span className="inline-flex size-7 items-center justify-center rounded-md bg-[#E77B5B] text-white">
              <Sparkles className="size-3.5" />
            </span>
            <span className="text-base font-bold tracking-tight text-white">
              BriefReady
            </span>
          </Link>
        </div>

        <div className="relative z-10 my-auto max-w-md space-y-5">
          <div className="font-mono text-[11px] uppercase tracking-[0.14em] text-white/60">
            FREELANCER WORKSPACE
          </div>

          <h1 className="text-4xl font-bold leading-[1.12] tracking-tight text-white xl:text-[2.65rem]">
            Every project starts with{' '}
            <span className="text-[#E77B5B]">shared clarity.</span>
          </h1>

          <div className="space-y-3 pt-1">
            <div className="rounded-lg border border-white/15 bg-white/[0.06] px-4 py-3.5 backdrop-blur-xs">
              <div className="font-mono text-[10px] uppercase tracking-wider text-white/55">
                EVIDENCE VERIFIED
              </div>
              <div className="mt-1 font-mono text-xs text-white/90">
                &ldquo;Users must register with email&rdquo; -&gt; Confirmed Functional
              </div>
            </div>

            <div className="flex items-center gap-2.5 rounded-lg border border-white/15 bg-white/[0.06] px-4 py-3 text-xs text-white/90 backdrop-blur-xs">
              <Check className="size-3.5 shrink-0 text-[#E77B5B]" />
              <span>Zero-login client clarification forms ready</span>
            </div>
          </div>
        </div>

        <div className="relative z-10 font-mono text-[11px] text-white/50">
          BriefReady · AI Requirement Intelligence
        </div>
      </aside>

      {/* Right Form Panel (Warm Cream) */}
      <main className="flex flex-1 flex-col justify-center bg-[#FAF8F3] px-6 py-12">
        <div className="mx-auto w-full max-w-[380px]">
          <Link to="/" className="mb-8 inline-flex items-center gap-2 lg:hidden">
            <span className="inline-flex size-7 items-center justify-center rounded-md bg-[#E77B5B] text-white">
              <Sparkles className="size-3.5" />
            </span>
            <span className="text-base font-bold tracking-tight text-[#30312E]">
              BriefReady
            </span>
          </Link>

          <h2 className="text-2xl font-bold tracking-tight text-[#30312E]">
            Create your account
          </h2>
          <p className="mt-1.5 text-sm text-[#686862]">
            Start turning vague client briefs into verified execution plans.
          </p>

          {error && (
            <div
              role="alert"
              className="mt-5 flex items-start gap-2.5 rounded-lg border border-[#F5C7B8] bg-[#FDF1ED] px-3.5 py-3 text-xs leading-relaxed text-[#9E3E22]"
            >
              <AlertCircle className="mt-0.5 size-4 shrink-0 text-[#C85A3B]" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-6 grid gap-4">
            <div className="grid gap-1.5">
              <Label htmlFor="signup-name" className="text-xs font-semibold text-[#30312E]">
                Full name
              </Label>
              <Input
                id="signup-name"
                type="text"
                autoComplete="name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Alex Rivera"
                className="h-10 border-[#DCD6C8] bg-white text-sm text-[#30312E] placeholder:text-[#91908A] focus-visible:border-[#E77B5B] focus-visible:ring-[#E77B5B]/25"
              />
            </div>

            <div className="grid gap-1.5">
              <Label htmlFor="signup-email" className="text-xs font-semibold text-[#30312E]">
                Email address
              </Label>
              <Input
                id="signup-email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="alex@studio.com"
                className="h-10 border-[#DCD6C8] bg-white text-sm text-[#30312E] placeholder:text-[#91908A] focus-visible:border-[#E77B5B] focus-visible:ring-[#E77B5B]/25"
              />
            </div>

            <div className="grid gap-1.5">
              <Label htmlFor="signup-password" className="text-xs font-semibold text-[#30312E]">
                Password
              </Label>
              <div className="relative">
                <Input
                  id="signup-password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="new-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="At least 8 characters"
                  className="h-10 border-[#DCD6C8] bg-white pr-10 text-sm text-[#30312E] placeholder:text-[#91908A] focus-visible:border-[#E77B5B] focus-visible:ring-[#E77B5B]/25"
                />
                <button
                  type="button"
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  onClick={() => setShowPassword((v) => !v)}
                  className="absolute top-1/2 right-3 -translate-y-1/2 text-[#91908A] hover:text-[#30312E]"
                >
                  {showPassword ? <EyeOff className="size-4" /> : <Eye className="size-4" />}
                </button>
              </div>
            </div>

            <div className="grid gap-1.5">
              <Label htmlFor="signup-confirm" className="text-xs font-semibold text-[#30312E]">
                Confirm password
              </Label>
              <Input
                id="signup-confirm"
                type={showPassword ? 'text' : 'password'}
                autoComplete="new-password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="Re-enter your password"
                className="h-10 border-[#DCD6C8] bg-white text-sm text-[#30312E] placeholder:text-[#91908A] focus-visible:border-[#E77B5B] focus-visible:ring-[#E77B5B]/25"
              />
            </div>

            <Button
              type="submit"
              disabled={submitting}
              className="mt-1 h-10 w-full bg-[#E77B5B] text-sm font-semibold text-white hover:bg-[#D66949]"
            >
              {submitting ? (
                <>
                  <Loader2 className="size-4 animate-spin" />
                  Creating account...
                </>
              ) : (
                <>
                  Create account
                  <ArrowRight className="size-4" />
                </>
              )}
            </Button>
          </form>

          <p className="mt-6 text-center text-xs text-[#686862]">
            Already have an account?{' '}
            <Link to="/login" className="font-semibold text-[#E77B5B] hover:underline">
              Log in
            </Link>
          </p>
        </div>
      </main>
    </div>
  );
}
