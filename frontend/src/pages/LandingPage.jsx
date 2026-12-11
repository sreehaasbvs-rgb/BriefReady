import { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { ArrowRight, Check, Menu, Sparkles, X } from 'lucide-react';
import {
  MagneticButton,
  PageTransition,
  editorialEase,
} from '../components/motion/MotionPrimitives';
import { HeroAmbientLayer } from '../components/visuals/AmbientBackground';
import { useAuth } from '../context/AuthContext';

gsap.registerPlugin(ScrollTrigger);

const SCENARIOS = [
  {
    id: 'jewelry',
    title: 'Handmade Jewelry Store',
    clientText:
      '“Hey! We want an online store for our handmade jewelry. Make it look modern, let people pay easily, and send order updates.”',
    requirements: [
      { id: 'REQ-01', status: 'Verified', text: 'Customer product catalog & online checkout' },
      { id: 'REQ-02', status: 'Ambiguous', text: 'Visual style (“modern”) needs concrete examples' },
    ],
    questions: [
      {
        q: 'How would you like customers to pay for their orders?',
        options: ['UPI', 'Credit or debit card', 'Cash on delivery', 'Not sure yet'],
      },
      {
        q: 'How would you like customers to receive order updates?',
        options: ['Email', 'WhatsApp', 'SMS'],
      },
    ],
    blueprint: [
      'T-01 · Product catalog & customer accounts',
      'T-02 · UPI & card checkout integration',
      'T-03 · Automated Email & WhatsApp order alerts',
    ],
  },
  {
    id: 'yoga',
    title: 'Yoga Studio Booking',
    clientText:
      '“We need a website where studio members can book weekly classes and instructors can manage their own schedules.”',
    requirements: [
      { id: 'REQ-01', status: 'Verified', text: 'Member class booking & weekly schedule view' },
      { id: 'REQ-02', status: 'Verified', text: 'Instructor schedule management' },
    ],
    questions: [
      {
        q: 'Who should be able to access the website?',
        options: ['Anyone visiting', 'Registered users only', 'Customers & admins'],
      },
      {
        q: 'Do you already have a website domain or hosting account?',
        options: ['Yes, already set up', 'No, need help', 'Not sure yet'],
      },
    ],
    blueprint: [
      'T-01 · Member & instructor role access',
      'T-02 · Weekly class calendar & capacity limits',
      'T-03 · Production deployment on client domain',
    ],
  },
  {
    id: 'portal',
    title: 'Consulting Client Portal',
    clientText:
      '“Build a fast portal for our consulting team to share confidential PDFs with clients and keep everything secure.”',
    requirements: [
      { id: 'REQ-01', status: 'Verified', text: 'Team-to-client PDF sharing & access control' },
      { id: 'REQ-02', status: 'Verified', text: 'Fast response & sensitive file protection' },
    ],
    questions: [
      {
        q: 'Roughly how many people will use the portal at the same time?',
        options: ['Under 100', '100 to 1,000', '1,000+'],
      },
      {
        q: 'Will the platform handle sensitive personal or financial files?',
        options: ['Yes', 'No'],
      },
    ],
    blueprint: [
      'T-01 · Encrypted PDF storage & role permissions',
      'T-02 · Team upload & client download workspace',
      'T-03 · Privacy safeguards & access audit logs',
    ],
  },
];

const CAPABILITIES = [
  {
    index: '01',
    label: 'EVIDENCE TRACEABILITY',
    title: 'Every requirement stays anchored to its source.',
    body: 'BriefReady links each extracted requirement directly to the client’s original sentence or form reply—flagging ambiguity instead of guessing.',
  },
  {
    index: '02',
    label: 'PLAIN-ENGLISH CLARIFICATION',
    title: 'Zero-login client forms people actually finish.',
    body: 'Technical gaps become everyday questions with simple choices, “Not sure yet” fallbacks, and a calm mobile-friendly flow.',
  },
  {
    index: '03',
    label: 'DEVELOPER SPECIFICATION',
    title: 'Confirmed scope kept strictly separate from AI advice.',
    body: 'Generate an ordered execution blueprint with tasks, dependencies, and unresolved decisions clearly separated from optional AI suggestions.',
  },
];

export default function LandingPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const capabilitiesRef = useRef(null);

  const [activeScenarioId, setActiveScenarioId] = useState('jewelry');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const scenario =
    SCENARIOS.find((s) => s.id === activeScenarioId) || SCENARIOS[0];

  useEffect(() => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const ctx = gsap.context(() => {
      gsap.fromTo(
        '.capability-row',
        { opacity: 0.2, y: 22 },
        {
          opacity: 1,
          y: 0,
          duration: 0.55,
          stagger: 0.14,
          ease: 'power3.out',
          scrollTrigger: {
            trigger: capabilitiesRef.current,
            start: 'top 78%',
            toggleActions: 'play none none reverse',
          },
        }
      );
    }, capabilitiesRef);

    return () => ctx.revert();
  }, []);

  return (
    <PageTransition>
      <div style={{ minHeight: '100vh', background: 'var(--bg-canvas)', color: 'var(--text-primary)' }}>
        {/* Sticky Modern SaaS Header */}
        <header
          style={{
            position: 'sticky',
            top: 0,
            zIndex: 40,
            background: 'rgba(250, 248, 243, 0.92)',
            borderBottom: '1px solid var(--border-subtle)',
          }}
        >
          <div
            className="container-wide"
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              padding: '0.88rem 0',
              gap: '1rem',
            }}
          >
            <Link to="/" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.55rem' }}>
              <span
                style={{
                  width: 30,
                  height: 30,
                  borderRadius: 'var(--radius-sm)',
                  background: 'var(--accent-teal)',
                  display: 'inline-flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#FFFFFF',
                }}
              >
                <Sparkles size={15} />
              </span>
              <span className="font-display" style={{ fontSize: '1.22rem' }}>
                BriefReady
              </span>
            </Link>

            <nav className="desktop-nav" style={{ display: 'flex', alignItems: 'center', gap: '1.5rem' }}>
              <a href="#demo" style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
                Live Demo
              </a>
              <a href="#capabilities" style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
                Capabilities
              </a>

              {user ? (
                <Link to="/projects" className="btn-primary">
                  My Projects
                  <ArrowRight size={15} />
                </Link>
              ) : (
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                  <Link to="/login" className="btn-secondary" style={{ padding: '0.48rem 0.95rem' }}>
                    Log in
                  </Link>
                  <Link to="/signup" className="btn-primary" style={{ padding: '0.5rem 1.05rem' }}>
                    Sign up
                    <ArrowRight size={15} />
                  </Link>
                </div>
              )}
            </nav>

            <button
              type="button"
              className="mobile-menu-btn btn-secondary"
              aria-label="Toggle navigation menu"
              onClick={() => setMobileMenuOpen((v) => !v)}
              style={{ padding: '0.45rem 0.65rem' }}
            >
              {mobileMenuOpen ? <X size={18} /> : <Menu size={18} />}
            </button>
          </div>

          <AnimatePresence>
            {mobileMenuOpen && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                transition={{ duration: 0.22, ease: editorialEase }}
                style={{ overflow: 'hidden', borderTop: '1px solid var(--border-subtle)', background: '#FFFFFF' }}
              >
                <div className="container-wide" style={{ display: 'grid', gap: '0.8rem', padding: '1rem 0' }}>
                  <a href="#demo" onClick={() => setMobileMenuOpen(false)} style={{ fontSize: '0.94rem', fontWeight: 500 }}>
                    Live Demo
                  </a>
                  <a href="#capabilities" onClick={() => setMobileMenuOpen(false)} style={{ fontSize: '0.94rem', fontWeight: 500 }}>
                    Capabilities
                  </a>
                  {user ? (
                    <Link to="/projects" className="btn-primary" onClick={() => setMobileMenuOpen(false)}>
                      My Projects
                    </Link>
                  ) : (
                    <div style={{ display: 'flex', gap: '0.65rem' }}>
                      <Link to="/login" className="btn-secondary" style={{ flex: 1 }} onClick={() => setMobileMenuOpen(false)}>
                        Log in
                      </Link>
                      <Link to="/signup" className="btn-primary" style={{ flex: 1 }} onClick={() => setMobileMenuOpen(false)}>
                        Sign up
                      </Link>
                    </div>
                  )}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </header>

        {/* Hero Section with Animated Ambient Mesh, Grid & Floating UI Fragments */}
        <section style={{ position: 'relative', padding: '5rem 0 4.5rem', borderBottom: '1px solid var(--border-subtle)', overflow: 'hidden' }}>
          <HeroAmbientLayer />

          <div className="container-wide" style={{ position: 'relative', zIndex: 1 }}>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '2.5rem', alignItems: 'center' }}>
              <div>
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.38, ease: editorialEase }}
                >
                  <span className="badge badge-teal font-mono" style={{ marginBottom: '1.25rem' }}>
                    AI REQUIREMENT INTELLIGENCE
                  </span>
                </motion.div>

                <motion.h1
                  className="font-display"
                  initial={{ opacity: 0, y: 16 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.48, delay: 0.06, ease: editorialEase }}
                  style={{
                    fontSize: 'clamp(2.55rem, 5vw, 4.15rem)',
                    lineHeight: 1.06,
                    margin: '0 0 1.25rem',
                    color: 'var(--text-primary)',
                  }}
                >
                  Turn unclear client briefs into{' '}
                  <span style={{ color: 'var(--accent-coral)' }}>verified</span>{' '}
                  build plans.
                </motion.h1>

                <motion.p
                  initial={{ opacity: 0, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.44, delay: 0.14, ease: editorialEase }}
                  style={{
                    fontSize: '1.08rem',
                    color: 'var(--text-secondary)',
                    maxWidth: '540px',
                    margin: '0 0 2rem',
                  }}
                >
                  BriefReady extracts grounded requirements from raw client messages,
                  collects missing decisions via a zero-login form, and outputs a
                  developer-ready specification.
                </motion.p>

                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.4, delay: 0.2, ease: editorialEase }}
                  style={{ display: 'flex', flexWrap: 'wrap', gap: '0.85rem', alignItems: 'center' }}
                >
                  <MagneticButton
                    className="btn-primary"
                    style={{ padding: '0.84rem 1.65rem', fontSize: '0.95rem' }}
                    onClick={() => navigate(user ? '/projects' : '/signup')}
                  >
                    {user ? 'My Projects' : 'Start Free Workspace'}
                    <ArrowRight size={16} />
                  </MagneticButton>
                  <a href="#demo" className="btn-secondary" style={{ padding: '0.82rem 1.4rem', fontSize: '0.94rem' }}>
                    See Live Transformation
                  </a>
                </motion.div>
              </div>

              {/* Layered Floating Requirement Fragments */}
              <motion.div
                initial={{ opacity: 0, y: 18 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.55, delay: 0.22, ease: editorialEase }}
                style={{ position: 'relative', display: 'grid', gap: '0.9rem' }}
              >
                <div
                  className="editorial-sheet"
                  style={{
                    padding: '1.25rem 1.4rem',
                    borderLeft: '3px solid var(--accent-teal)',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                    <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--accent-teal)' }}>
                      REQ-001 · EVIDENCE VERIFIED
                    </span>
                    <span className="badge badge-teal">Supported</span>
                  </div>
                  <div style={{ fontSize: '0.94rem', fontWeight: 600 }}>
                    Customer account registration & email confirmation
                  </div>
                </div>

                <div
                  className="editorial-sheet"
                  style={{
                    padding: '1.25rem 1.4rem',
                    marginLeft: 'clamp(0px, 3vw, 2rem)',
                    borderLeft: '3px solid var(--accent-coral)',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.35rem' }}>
                    <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--accent-coral-hover)' }}>
                      GAP DETECTED · CLIENT CLARIFICATION
                    </span>
                    <span className="badge badge-coral">Pending</span>
                  </div>
                  <div style={{ fontSize: '0.92rem', color: 'var(--text-secondary)' }}>
                    “How would you like customers to pay for their orders?”
                  </div>
                </div>

                <div
                  className="surface-panel"
                  style={{
                    padding: '1rem 1.35rem',
                    background: 'rgba(255, 255, 255, 0.85)',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    flexWrap: 'wrap',
                    gap: '0.5rem',
                  }}
                >
                  <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                    OUTPUT · 9-SECTION SPEC
                  </span>
                  <span style={{ fontSize: '0.86rem', fontWeight: 600, color: 'var(--accent-teal)' }}>
                    Confirmed scope separated from AI advice
                  </span>
                </div>
              </motion.div>
            </div>

            {/* Integrated Interactive Product Demonstration */}
            <div id="demo" style={{ marginTop: '4.5rem' }}>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '0.75rem',
                  marginBottom: '1.25rem',
                }}
              >
                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  {SCENARIOS.map((sc) => {
                    const active = sc.id === activeScenarioId;
                    return (
                      <button
                        key={sc.id}
                        type="button"
                        onClick={() => setActiveScenarioId(sc.id)}
                        className={active ? 'btn-teal' : 'btn-secondary'}
                        style={{ padding: '0.45rem 0.95rem', fontSize: '0.82rem' }}
                      >
                        {sc.title}
                      </button>
                    );
                  })}
                </div>
                <span className="font-mono" style={{ fontSize: '0.73rem', color: 'var(--text-muted)' }}>
                  INTERACTIVE WORKFLOW PREVIEW
                </span>
              </div>

              <AnimatePresence mode="wait">
                <motion.div
                  key={scenario.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -8 }}
                  transition={{ duration: 0.28, ease: editorialEase }}
                  className="editorial-sheet"
                  style={{ padding: '1.75rem' }}
                >
                  <div
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'repeat(auto-fit, minmax(230px, 1fr))',
                      gap: '1.5rem',
                      alignItems: 'start',
                    }}
                  >
                    {/* Column 1: Informal Client Message */}
                    <div>
                      <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                        01 · CLIENT REQUEST
                      </span>
                      <p style={{ margin: '0.75rem 0 0', fontSize: '0.96rem', lineHeight: 1.6, fontStyle: 'italic', color: 'var(--text-secondary)' }}>
                        {scenario.clientText}
                      </p>
                    </div>

                    {/* Column 2: Structured Requirements */}
                    <div style={{ borderLeft: '1px solid var(--border-subtle)', paddingLeft: '1.25rem' }}>
                      <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--accent-teal)' }}>
                        02 · STRUCTURED REQUIREMENTS
                      </span>
                      <div style={{ display: 'grid', gap: '0.65rem', marginTop: '0.75rem' }}>
                        {scenario.requirements.map((r) => (
                          <div key={r.id}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', marginBottom: '0.2rem' }}>
                              <span className="font-mono" style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>{r.id}</span>
                              <span className={r.status === 'Verified' ? 'badge badge-teal' : 'badge badge-coral'}>
                                {r.status}
                              </span>
                            </div>
                            <div style={{ fontSize: '0.88rem', fontWeight: 500 }}>{r.text}</div>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Column 3: Everyday-English Questions */}
                    <div style={{ borderLeft: '1px solid var(--border-subtle)', paddingLeft: '1.25rem' }}>
                      <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--accent-coral-hover)' }}>
                        03 · CLARIFICATION OPTIONS
                      </span>
                      <div style={{ display: 'grid', gap: '0.85rem', marginTop: '0.75rem' }}>
                        {scenario.questions.map((item, idx) => (
                          <div key={idx}>
                            <div style={{ fontSize: '0.86rem', fontWeight: 600, marginBottom: '0.35rem' }}>
                              {item.q}
                            </div>
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.3rem' }}>
                              {item.options.map((opt) => (
                                <span key={opt} className="badge badge-neutral" style={{ fontSize: '0.7rem' }}>
                                  {opt}
                                </span>
                              ))}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Column 4: Development-Ready Brief */}
                    <div style={{ borderLeft: '1px solid var(--border-subtle)', paddingLeft: '1.25rem' }}>
                      <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--accent-teal)' }}>
                        04 · BUILD PLAN
                      </span>
                      <div style={{ display: 'grid', gap: '0.55rem', marginTop: '0.75rem' }}>
                        {scenario.blueprint.map((task) => (
                          <div key={task} style={{ display: 'flex', alignItems: 'flex-start', gap: '0.45rem', fontSize: '0.85rem', fontWeight: 500 }}>
                            <Check size={14} color="var(--accent-teal)" style={{ marginTop: '0.2rem', flexShrink: 0 }} />
                            <span>{task}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </motion.div>
              </AnimatePresence>
            </div>
          </div>
        </section>

        {/* Crisp White Capabilities Band */}
        <section
          id="capabilities"
          ref={capabilitiesRef}
          style={{
            background: '#FFFFFF',
            borderBottom: '1px solid var(--border-subtle)',
            padding: '4.5rem 0',
          }}
        >
          <div className="container-wide">
            {CAPABILITIES.map((item, idx) => (
              <div
                key={item.index}
                className="capability-row"
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
                  gap: '1.75rem',
                  padding: '2.25rem 0',
                  borderBottom: idx < CAPABILITIES.length - 1 ? '1px solid var(--border-subtle)' : 'none',
                  alignItems: 'baseline',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <span className="font-mono" style={{ fontSize: '0.82rem', color: 'var(--accent-coral)' }}>
                    {item.index}
                  </span>
                  <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--accent-teal)' }}>
                    {item.label}
                  </span>
                </div>
                <h2 className="font-display" style={{ margin: 0, fontSize: '1.55rem', lineHeight: 1.2 }}>
                  {item.title}
                </h2>
                <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
                  {item.body}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* Deep Petrol Teal CTA Band */}
        <section
          style={{
            position: 'relative',
            background: 'var(--accent-teal)',
            color: '#FAF8F3',
            padding: '4.25rem 0',
            overflow: 'hidden',
          }}
        >
          <div
            className="container-wide"
            style={{
              position: 'relative',
              zIndex: 1,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '2rem',
            }}
          >
            <div style={{ maxWidth: '600px' }}>
              <h2 className="font-display" style={{ fontSize: 'clamp(1.85rem, 3.4vw, 2.65rem)', lineHeight: 1.12, margin: '0 0 0.65rem' }}>
                Ready to turn ambiguity into a signed-off plan?
              </h2>
              <p style={{ margin: 0, opacity: 0.88, fontSize: '0.98rem' }}>
                Create your freelancer workspace in seconds. Clients never need an account.
              </p>
            </div>
            <MagneticButton
              className="btn-primary"
              style={{ padding: '0.85rem 1.7rem', fontSize: '0.95rem' }}
              onClick={() => navigate(user ? '/workspace' : '/signup')}
            >
              <Check size={16} />
              {user ? 'Go to Workspace' : 'Create Free Account'}
            </MagneticButton>
          </div>
        </section>

        {/* Footer */}
        <footer style={{ background: '#FAF8F3', borderTop: '1px solid var(--border-subtle)', padding: '2rem 0' }}>
          <div
            className="container-wide"
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: '1rem',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
              <strong style={{ color: 'var(--text-primary)' }}>BriefReady</strong>
              <span>·</span>
              <span>AI Requirement Intelligence</span>
            </div>
            <div style={{ display: 'flex', gap: '1.25rem', fontSize: '0.88rem', color: 'var(--text-secondary)' }}>
              <Link to="/login">Log in</Link>
              <Link to="/signup" style={{ color: 'var(--accent-coral)', fontWeight: 600 }}>
                Sign up
              </Link>
            </div>
          </div>
        </footer>
      </div>
    </PageTransition>
  );
}
