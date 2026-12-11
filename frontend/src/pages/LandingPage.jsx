import { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { ArrowRight, Check, Sparkles } from 'lucide-react';
import { PageTransition, editorialEase } from '@/components/motion/MotionPrimitives';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';
import { useAuth } from '@/context/AuthContext';

gsap.registerPlugin(ScrollTrigger);

const EDITORIAL_PILLARS = [
  {
    tag: '01 · TRACEABILITY',
    heading: 'Every requirement anchored to its exact source.',
    copy: 'BriefReady separates what your client actually asked for from assumptions—preserving original sentences and client replies side by side.',
  },
  {
    tag: '02 · CLIENT CLARITY',
    heading: 'Questions written in everyday English.',
    copy: 'Clients receive a calm, guided form with simple choices—no technical jargon, no account creation, and zero friction.',
  },
  {
    tag: '03 · DEVELOPER BLUEPRINT',
    heading: 'An actionable build plan, not a wall of prose.',
    copy: 'Walk into kickoff with ordered development tasks, explicit constraints, and AI suggestions clearly marked apart from confirmed scope.',
  },
];

export default function LandingPage() {
  const { user } = useAuth();
  const pillarsRef = useRef(null);

  useEffect(() => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const ctx = gsap.context(() => {
      gsap.fromTo(
        '.editorial-row',
        { opacity: 0.2, y: 20 },
        {
          opacity: 1,
          y: 0,
          duration: 0.55,
          stagger: 0.14,
          ease: 'power3.out',
          scrollTrigger: {
            trigger: pillarsRef.current,
            start: 'top 78%',
            toggleActions: 'play none none reverse',
          },
        }
      );
    }, pillarsRef);

    return () => ctx.revert();
  }, []);

  return (
    <PageTransition>
      <div className="min-h-screen bg-background text-foreground">
        {/* Sticky Editorial Header */}
        <header className="sticky top-0 z-40 border-b border-border bg-background/95 backdrop-blur-xs">
          <div className="mx-auto flex w-full max-w-[1180px] items-center justify-between gap-4 px-5 py-3.5">
            <Link to="/" className="inline-flex items-center gap-2.5">
              <span className="inline-flex size-8 items-center justify-center rounded-md bg-primary text-primary-foreground shadow-xs">
                <Sparkles className="size-4" />
              </span>
              <span className="text-[1.18rem] font-bold tracking-tight">BriefReady</span>
            </Link>

            <nav className="flex items-center gap-2.5">
              {user ? (
                <Button asChild>
                  <Link to="/workspace">
                    Open Workspace
                    <ArrowRight className="size-4" />
                  </Link>
                </Button>
              ) : (
                <>
                  <Button variant="outline" asChild className="bg-card">
                    <Link to="/login">Log in</Link>
                  </Button>
                  <Button asChild>
                    <Link to="/signup">
                      Sign up
                      <ArrowRight className="size-4" />
                    </Link>
                  </Button>
                </>
              )}
            </nav>
          </div>
        </header>

        {/* Asymmetrical Editorial Hero */}
        <section className="border-b border-border py-16 md:py-20">
          <div className="mx-auto grid w-full max-w-[1180px] grid-cols-1 items-center gap-12 px-5 lg:grid-cols-[1.2fr_0.8fr]">
            <div>
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, ease: editorialEase }}
              >
                <Badge
                  variant="outline"
                  className="mb-5 rounded-md border-[#F5C7B8] bg-[#FDF1ED] px-2.5 py-1 font-mono text-[0.72rem] font-medium tracking-wider text-[#C85A3B]"
                >
                  CLARITY BEFORE CODE
                </Badge>
              </motion.div>

              <motion.h1
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.06, ease: editorialEase }}
                className="mb-5 text-4xl leading-[1.07] font-extrabold tracking-tight text-foreground sm:text-5xl lg:text-[3.75rem]"
              >
                Turn vague client briefs into a{' '}
                <span className="text-primary">clear</span> development plan.
              </motion.h1>

              <motion.p
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.45, delay: 0.14, ease: editorialEase }}
                className="mb-8 max-w-[540px] text-base leading-relaxed text-muted-foreground sm:text-[1.06rem]"
              >
                BriefReady extracts verified scope from informal client messages, gathers
                missing answers through a zero-login form, and produces a concise developer
                execution specification.
              </motion.p>

              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: 0.2, ease: editorialEase }}
                className="flex flex-wrap gap-3"
              >
                {user ? (
                  <Button size="lg" asChild>
                    <Link to="/workspace">
                      Open Workspace
                      <ArrowRight className="size-4" />
                    </Link>
                  </Button>
                ) : (
                  <>
                    <Button size="lg" asChild>
                      <Link to="/signup">
                        Get started free
                        <ArrowRight className="size-4" />
                      </Link>
                    </Button>
                    <Button size="lg" variant="outline" asChild className="bg-card">
                      <Link to="/login">Log in</Link>
                    </Button>
                  </>
                )}
              </motion.div>
            </div>

            {/* Before -> After Editorial Cards */}
            <motion.div
              initial={{ opacity: 0, y: 18 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.55, delay: 0.24, ease: editorialEase }}
              className="grid gap-4"
            >
              <Card className="border-border bg-card shadow-xs">
                <CardContent className="space-y-2.5">
                  <span className="font-mono text-[0.72rem] tracking-wider text-[#91908A]">
                    INFORMAL CLIENT MESSAGE
                  </span>
                  <p className="text-[0.98rem] italic leading-relaxed text-muted-foreground">
                    “We need a website for our studio where customers can book classes and
                    pay easily. Make it look clean.”
                  </p>
                </CardContent>
              </Card>

              <Card className="border-[#F5C7B8] bg-card shadow-sm">
                <CardContent className="space-y-3">
                  <span className="font-mono text-[0.72rem] tracking-wider text-primary">
                    VERIFIED EXECUTION PLAN
                  </span>
                  <div className="grid gap-2.5">
                    {[
                      'Class booking & schedule management',
                      'UPI & card checkout (client confirmed)',
                      'Ordered build tasks & open decisions',
                    ].map((line) => (
                      <div
                        key={line}
                        className="flex items-center gap-2.5 text-[0.92rem] font-medium text-foreground"
                      >
                        <span className="inline-flex size-5 shrink-0 items-center justify-center rounded-full bg-accent text-primary">
                          <Check className="size-3" />
                        </span>
                        <span>{line}</span>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          </div>
        </section>

        {/* Editorial Value Pillars */}
        <section ref={pillarsRef} className="mx-auto w-full max-w-[1180px] px-5 py-16 pb-20">
          <div className="grid">
            {EDITORIAL_PILLARS.map((item, idx) => (
              <div key={item.tag}>
                <div className="editorial-row grid grid-cols-1 items-baseline gap-5 py-8 md:grid-cols-[0.7fr_1.1fr_1.2fr]">
                  <span className="font-mono text-xs tracking-wider text-primary">
                    {item.tag}
                  </span>
                  <h2 className="text-xl font-bold tracking-tight text-foreground">
                    {item.heading}
                  </h2>
                  <p className="text-[0.95rem] leading-relaxed text-muted-foreground">
                    {item.copy}
                  </p>
                </div>
                {idx < EDITORIAL_PILLARS.length - 1 && <Separator />}
              </div>
            ))}
          </div>
        </section>

        {/* Footer */}
        <footer className="border-t border-border bg-card py-8">
          <div className="mx-auto flex w-full max-w-[1180px] flex-wrap items-center justify-between gap-4 px-5">
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <strong className="text-foreground">BriefReady</strong>
              <span>·</span>
              <span>From Ambiguity to Execution</span>
            </div>
            <div className="flex items-center gap-5 text-sm text-muted-foreground">
              <Link to="/login" className="hover:text-foreground transition-colors">
                Log in
              </Link>
              <Link to="/signup" className="font-semibold text-primary hover:underline">
                Sign up
              </Link>
            </div>
          </div>
        </footer>
      </div>
    </PageTransition>
  );
}
