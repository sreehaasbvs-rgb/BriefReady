import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { AlertCircle, ArrowRight, Check, Eye, EyeOff, Loader2, Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Checkbox } from '@/components/ui/checkbox';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { useAuth } from '@/context/AuthContext';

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

  const destination = location.state?.from || '/workspace';

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!email.trim() || !password) {
      setError('Please enter both your email address and password.');
      return;
    }

    setSubmitting(true);
    try {
      await login({ email: email.trim(), password, remember_me: rememberMe });
      navigate(destination, { replace: true });
    } catch (err) {
      setError(
        err?.message ||
          'Request failed. Please check that the BriefReady backend at http://127.0.0.1:8000 is responsive and try again.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen w-full bg-[#FAF8F3] text-[#30312E]">
      {/* Left Brand Panel (Deep Teal) */}
      <aside className="relative hidden w-1/2 flex-col justify-between overflow-hidden bg-[#0E5A54] p-10 text-white lg:flex">
        {/* Subtle Architectural Curve Lines */}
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

        {/* Top Logo */}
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

        {/* Center Value Message & Evidence Cards */}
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

        {/* Bottom Caption */}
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
            Welcome back
          </h2>
          <p className="mt-1.5 text-sm text-[#686862]">
            Log in to access your project briefs and client clarifications.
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
              <Label htmlFor="login-email" className="text-xs font-semibold text-[#30312E]">
                Email address
              </Label>
              <Input
                id="login-email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@studio.com"
                className="h-10 border-[#DCD6C8] bg-white text-sm text-[#30312E] placeholder:text-[#91908A] focus-visible:border-[#E77B5B] focus-visible:ring-[#E77B5B]/25"
              />
            </div>

            <div className="grid gap-1.5">
              <Label htmlFor="login-password" className="text-xs font-semibold text-[#30312E]">
                Password
              </Label>
              <div className="relative">
                <Input
                  id="login-password"
                  type={showPassword ? 'text' : 'password'}
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your password"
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

            <div className="flex items-center gap-2 pt-0.5">
              <Checkbox
                id="remember-me"
                checked={rememberMe}
                onCheckedChange={(checked) => setRememberMe(Boolean(checked))}
                className="border-[#DCD6C8] data-[state=checked]:border-[#E77B5B] data-[state=checked]:bg-[#E77B5B] data-[state=checked]:text-white"
              />
              <Label
                htmlFor="remember-me"
                className="cursor-pointer text-xs font-normal text-[#686862]"
              >
                Remember me for 30 days
              </Label>
            </div>

            <Button
              type="submit"
              disabled={submitting}
              className="mt-1 h-10 w-full bg-[#E77B5B] text-sm font-semibold text-white hover:bg-[#D66949]"
            >
              {submitting ? (
                <>
                  <Loader2 className="size-4 animate-spin" />
                  Logging in...
                </>
              ) : (
                <>
                  Log in
                  <ArrowRight className="size-4" />
                </>
              )}
            </Button>
          </form>

          <p className="mt-6 text-center text-xs text-[#686862]">
            Don&rsquo;t have an account?{' '}
            <Link to="/signup" className="font-semibold text-[#E77B5B] hover:underline">
              Sign up
            </Link>
          </p>

          <div className="mt-4 text-center">
            <Link
              to="/workspace"
              className="font-mono text-[11px] text-[#91908A] hover:text-[#30312E] underline underline-offset-4"
            >
              Continue in Demo Workspace -&gt;
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}
