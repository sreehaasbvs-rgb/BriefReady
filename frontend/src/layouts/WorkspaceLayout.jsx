import { useEffect, useState } from 'react';
import { Link, NavLink, useLocation, useNavigate, useParams } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import {
  ArrowLeft,
  Check,
  ChevronRight,
  FolderKanban,
  FolderPlus,
  LogOut,
  Menu,
  Sparkles,
  User as UserIcon,
  X,
} from 'lucide-react';
import { editorialEase } from '../components/motion/MotionPrimitives';
import { useAuth } from '../context/AuthContext';
import { useProjectSession } from '../hooks/useProjectSession';

const WORKFLOW_STEPS = [
  { key: 'analysis', label: 'Overview' },
  { key: 'requirements', label: 'Requirements' },
  { key: 'questions', label: 'Questions' },
  { key: 'form', label: 'Client Form' },
  { key: 'responses', label: 'Responses' },
  { key: 'reanalysis', label: 'Reanalysis' },
  { key: 'report', label: 'Execution Report' },
];

export function WorkspaceLayout({ children }) {
  const { projectId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const { activeProjectId } = useProjectSession(projectId);
  const effectiveId = projectId || activeProjectId;
  const showProjectRail = Boolean(projectId && effectiveId);

  const [scrolled, setScrolled] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  useEffect(() => {
    const onScroll = () => {
      setScrolled(window.scrollY > 8);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const currentStepIndex = WORKFLOW_STEPS.findIndex((s) =>
    location.pathname.endsWith(`/${s.key}`)
  );
  const currentStep = currentStepIndex >= 0 ? WORKFLOW_STEPS[currentStepIndex] : null;

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  return (
    <div className="app-frame bg-workspace-mesh">
      {/* Dark Graphite Top Application Header (#30312E) */}
      <header className={`workspace-topbar${scrolled ? ' is-scrolled' : ''}`}>
        <div className="workspace-topbar-inner">
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', minWidth: 0 }}>
            <Link to="/projects" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.7rem', flexShrink: 0 }}>
              <motion.span
                whileHover={{ scale: 1.04 }}
                whileTap={{ scale: 0.97 }}
                style={{
                  width: 38,
                  height: 38,
                  borderRadius: 'var(--radius-sm)',
                  background: 'var(--accent-coral)',
                  display: 'inline-flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#FFFFFF',
                }}
              >
                <Sparkles size={19} />
              </motion.span>
              <span className="font-display" style={{ fontSize: '1.45rem', lineHeight: 1, color: '#FFFFFF' }}>
                BriefReady
              </span>
            </Link>

            {showProjectRail && (
              <nav
                aria-label="Breadcrumb"
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.45rem',
                  fontSize: '1.0625rem',
                  color: 'rgba(255, 255, 255, 0.78)',
                  overflow: 'hidden',
                  paddingLeft: '0.9rem',
                  borderLeft: '1px solid rgba(255, 255, 255, 0.22)',
                }}
              >
                <Link
                  to="/projects"
                  style={{ color: 'rgba(255, 255, 255, 0.78)', fontWeight: 500, whiteSpace: 'nowrap' }}
                >
                  Projects
                </Link>
                <ChevronRight size={15} color="rgba(255, 255, 255, 0.55)" />
                <span className="font-mono" style={{ fontSize: '0.9375rem', color: '#F5C5B6', fontWeight: 600 }}>
                  #{effectiveId}
                </span>
                {currentStep && (
                  <>
                    <ChevronRight size={15} color="rgba(255, 255, 255, 0.55)" />
                    <span style={{ color: '#FFFFFF', fontWeight: 600, whiteSpace: 'nowrap' }}>
                      {currentStep.label}
                    </span>
                  </>
                )}
              </nav>
            )}
          </div>

          {/* Desktop Action Controls */}
          <div className="workspace-desktop-actions" style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexShrink: 0 }}>
            <Link to="/projects" className="workspace-topbar-btn">
              <FolderKanban size={16} />
              My Projects
            </Link>
            <Link
              to="/workspace"
              className="btn-primary"
              style={{ padding: '0.52rem 1.05rem' }}
            >
              <FolderPlus size={16} />
              New Brief
            </Link>
            {user && (
              <>
                <Link to="/profile" className="workspace-topbar-btn">
                  <UserIcon size={16} />
                  {user.full_name.split(' ')[0]}
                </Link>
                <button
                  type="button"
                  onClick={handleLogout}
                  aria-label="Log out"
                  className="workspace-topbar-btn"
                >
                  <LogOut size={16} />
                  Log out
                </button>
              </>
            )}
          </div>

          {/* Mobile Menu Toggle */}
          <button
            type="button"
            className="workspace-mobile-toggle workspace-topbar-btn"
            aria-label="Toggle workspace navigation"
            onClick={() => setMobileMenuOpen((v) => !v)}
            style={{ padding: '0.5rem 0.7rem' }}
          >
            {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>

        {/* Responsive Mobile Menu Drawer */}
        <AnimatePresence>
          {mobileMenuOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              transition={{ duration: 0.2, ease: editorialEase }}
              style={{
                overflow: 'hidden',
                borderTop: '1px solid rgba(255, 255, 255, 0.14)',
                background: '#30312E',
              }}
            >
              <div className="container-wide" style={{ display: 'grid', gap: '0.45rem', padding: '1rem 0 1.25rem' }}>
                {showProjectRail &&
                  WORKFLOW_STEPS.map((step, idx) => {
                    const isActive = currentStepIndex === idx;
                    return (
                      <NavLink
                        key={step.key}
                        to={`/projects/${effectiveId}/${step.key}`}
                        onClick={() => setMobileMenuOpen(false)}
                        style={{
                          padding: '0.65rem 0.9rem',
                          borderRadius: 'var(--radius-sm)',
                          fontSize: '1.0625rem',
                          fontWeight: isActive ? 700 : 500,
                          color: '#FFFFFF',
                          background: isActive ? 'var(--accent-coral)' : 'rgba(255, 255, 255, 0.06)',
                        }}
                      >
                        {step.label}
                      </NavLink>
                    );
                  })}

                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.6rem', paddingTop: '0.7rem', borderTop: '1px solid rgba(255, 255, 255, 0.14)' }}>
                  <Link to="/projects" className="workspace-topbar-btn" onClick={() => setMobileMenuOpen(false)}>
                    <FolderKanban size={16} />
                    My Projects
                  </Link>
                  <Link to="/workspace" className="btn-primary" onClick={() => setMobileMenuOpen(false)} style={{ flex: 1 }}>
                    <FolderPlus size={16} />
                    New Brief
                  </Link>
                  {user && (
                    <>
                      <Link to="/profile" className="workspace-topbar-btn" onClick={() => setMobileMenuOpen(false)}>
                        <UserIcon size={16} />
                        Profile
                      </Link>
                      <button
                        type="button"
                        className="workspace-topbar-btn"
                        onClick={() => {
                          setMobileMenuOpen(false);
                          handleLogout();
                        }}
                      >
                        <LogOut size={16} />
                        Log out
                      </button>
                    </>
                  )}
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </header>

      {/* Connected Workspace Body */}
      {showProjectRail ? (
        <div className="app-workspace-body">
          {/* Deep Teal Left Project Sidebar (#176B68) */}
          <aside className="workspace-rail" aria-label="Project stages">
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '0 0.7rem 0.85rem',
                marginBottom: '0.75rem',
                borderBottom: '1px solid rgba(255, 255, 255, 0.18)',
              }}
            >
              <Link
                to="/projects"
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '0.4rem',
                  fontSize: '0.9375rem',
                  fontWeight: 600,
                  color: 'rgba(255, 255, 255, 0.9)',
                }}
              >
                <ArrowLeft size={15} />
                All Projects
              </Link>
              {currentStepIndex >= 0 && (
                <span className="font-mono" style={{ fontSize: '0.875rem', color: '#F5C5B6', fontWeight: 600 }}>
                  {currentStepIndex + 1}/{WORKFLOW_STEPS.length}
                </span>
              )}
            </div>

            <nav style={{ display: 'grid', gap: '0.3rem' }}>
              {WORKFLOW_STEPS.map((step, idx) => {
                const isCompleted = currentStepIndex > idx;
                const isActive = currentStepIndex === idx;
                return (
                  <NavLink
                    key={step.key}
                    to={`/projects/${effectiveId}/${step.key}`}
                    className={`workspace-rail-link${isActive ? ' is-active' : ''}`}
                  >
                    {isActive && (
                      <motion.span
                        layoutId="workspaceRailActive"
                        transition={{ duration: 0.22, ease: editorialEase }}
                        style={{
                          position: 'absolute',
                          inset: 0,
                          borderRadius: 'var(--radius-sm)',
                          background: 'var(--accent-coral)',
                          boxShadow: '0 2px 10px rgba(0, 0, 0, 0.14)',
                          zIndex: 0,
                        }}
                      />
                    )}
                    <span
                      className="font-mono"
                      style={{
                        position: 'relative',
                        zIndex: 1,
                        width: 26,
                        height: 26,
                        borderRadius: '999px',
                        display: 'inline-flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontSize: '0.875rem',
                        fontWeight: 600,
                        flexShrink: 0,
                        background: isActive
                          ? '#FFFFFF'
                          : isCompleted
                            ? 'rgba(255, 255, 255, 0.22)'
                            : 'rgba(255, 255, 255, 0.12)',
                        color: isActive ? 'var(--accent-coral)' : '#FFFFFF',
                      }}
                    >
                      {isCompleted ? <Check size={14} /> : `${idx + 1}`}
                    </span>
                    <span style={{ position: 'relative', zIndex: 1 }}>{step.label}</span>
                  </NavLink>
                );
              })}
            </nav>
          </aside>

          {/* Warm Cream Main Workspace Canvas (#FAF8F3) */}
          <main className="app-content-canvas">
            <nav className="workspace-mobile-stages" aria-label="Project stages mobile">
              {WORKFLOW_STEPS.map((step, idx) => {
                const isActive = currentStepIndex === idx;
                return (
                  <NavLink
                    key={step.key}
                    to={`/projects/${effectiveId}/${step.key}`}
                    className={isActive ? 'btn-primary' : 'btn-secondary'}
                    style={{ padding: '0.45rem 0.9rem', fontSize: '0.95rem', whiteSpace: 'nowrap', borderRadius: '999px' }}
                  >
                    {step.label}
                  </NavLink>
                );
              })}
            </nav>
            <div style={{ maxWidth: '1080px' }}>{children}</div>
          </main>
        </div>
      ) : (
        <main className="container-wide" style={{ flex: 1, padding: '2rem 0 4rem' }}>
          {children}
        </main>
      )}
    </div>
  );
}
