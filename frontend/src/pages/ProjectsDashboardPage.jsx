import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AnimatePresence, motion, useReducedMotion } from 'framer-motion';
import {
  ArrowRight,
  Calendar,
  CheckCircle2,
  Clock,
  FileText,
  FolderOpen,
  FolderPlus,
  Layers,
  MessageSquare,
  Search,
  Sparkles,
  Trash2,
  X,
} from 'lucide-react';
import { api } from '../api/client';
import { ErrorBanner } from '../components/common/ErrorBanner';
import { SkeletonBlock } from '../components/common/SkeletonBlock';
import { StatusBadge } from '../components/common/StatusBadge';
import {
  MagneticButton,
  PageTransition,
  StaggerContainer,
  StaggerItem,
  editorialEase,
} from '../components/motion/MotionPrimitives';
import { HeroAmbientLayer } from '../components/visuals/AmbientBackground';
import { useLanguage } from '../context/LanguageContext';
import { WorkspaceLayout } from '../layouts/WorkspaceLayout';

const PROJECT_STAGES = [
  'Draft',
  'Analysis completed',
  'Requirements reviewed',
  'Questions approved',
  'Client form generated',
  'Awaiting client response',
  'Responses received',
  'Reanalysis completed',
  'Execution report generated',
];

function formatDate(isoString) {
  if (!isoString) return '—';
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return '—';
  return date.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
}

function getStageIndex(stage) {
  const idx = PROJECT_STAGES.findIndex(
    (item) => item.toLowerCase() === String(stage || '').toLowerCase()
  );
  return idx >= 0 ? idx : 0;
}

function ProductPreviewComposition({ pointer }) {
  const reduceMotion = useReducedMotion();
  const { t } = useLanguage();

  const floatAnim = (duration, delay, yOffset) =>
    reduceMotion
      ? {}
      : {
          y: [0, yOffset, 0],
          transition: {
            duration,
            delay,
            repeat: Infinity,
            ease: 'easeInOut',
          },
        };

  return (
    <div
      style={{
        position: 'relative',
        minHeight: '340px',
        display: 'grid',
        gap: '0.85rem',
        alignContent: 'center',
        transform: reduceMotion
          ? undefined
          : `translate3d(${pointer.x * 6}px, ${pointer.y * 6}px, 0)`,
        transition: 'transform 0.25s ease-out',
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          paddingInline: '0.25rem',
        }}
      >
        <span
          className="font-mono"
          style={{ fontSize: '0.68rem', color: 'var(--text-muted)', letterSpacing: '0.07em' }}
        >
          {t('preview.eyebrow')}
        </span>
        <span
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.35rem',
            fontSize: '0.7rem',
            color: 'var(--accent-teal)',
            fontWeight: 600,
          }}
        >
          <span
            style={{
              width: 7,
              height: 7,
              borderRadius: '999px',
              background: 'var(--accent-teal)',
            }}
          />
          {t('preview.sampleWorkflow')}
        </span>
      </div>

      {/* Panel 1: AI Requirement Analysis */}
      <motion.div
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45, ease: editorialEase }}
        style={{ marginRight: '1.5rem' }}
      >
        <motion.div
          animate={floatAnim(5.5, 0, -5)}
          className="editorial-sheet"
          style={{
            padding: '1rem 1.15rem',
            borderLeft: '3px solid var(--accent-teal)',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
              <Sparkles size={14} color="var(--accent-teal)" />
              <strong style={{ fontSize: '0.88rem', color: 'var(--text-primary)' }}>
                {t('preview.card1Title')}
              </strong>
            </div>
            <span className="badge badge-teal">{t('preview.card1Badge')}</span>
          </div>
          <ul style={{ margin: 0, paddingLeft: '1.1rem', fontSize: '0.8rem', color: 'var(--text-secondary)', display: 'grid', gap: '0.2rem' }}>
            <li>{t('preview.card1Item1')}</li>
            <li>{t('preview.card1Item2')}</li>
            <li>{t('preview.card1Item3')}</li>
          </ul>
        </motion.div>
      </motion.div>

      {/* Panel 2: Clarification Questions */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.48, delay: 0.12, ease: editorialEase }}
        style={{ marginLeft: '1.5rem' }}
      >
        <motion.div
          animate={floatAnim(6.2, 0.4, -6)}
          className="editorial-sheet"
          style={{
            padding: '1rem 1.15rem',
            borderLeft: '3px solid var(--accent-coral)',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
              <MessageSquare size={14} color="var(--accent-coral)" />
              <strong style={{ fontSize: '0.88rem', color: 'var(--text-primary)' }}>
                {t('preview.card2Title')}
              </strong>
            </div>
            <span className="badge badge-coral">{t('preview.card2Badge')}</span>
          </div>
          <ul style={{ margin: 0, paddingLeft: '1.1rem', fontSize: '0.8rem', color: 'var(--text-secondary)', display: 'grid', gap: '0.2rem' }}>
            <li>{t('preview.card2Item1')}</li>
            <li>{t('preview.card2Item2')}</li>
            <li>{t('preview.card2Item3')}</li>
          </ul>
        </motion.div>
      </motion.div>

      {/* Panel 3: Project Readiness */}
      <motion.div
        initial={{ opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.24, ease: editorialEase }}
        style={{ marginRight: '0.75rem' }}
      >
        <motion.div
          animate={floatAnim(5.8, 0.8, -4)}
          className="editorial-sheet"
          style={{
            padding: '1rem 1.15rem',
            borderLeft: '3px solid var(--text-primary)',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
              <CheckCircle2 size={14} color="var(--accent-teal)" />
              <strong style={{ fontSize: '0.88rem', color: 'var(--text-primary)' }}>
                {t('preview.card3Title')}
              </strong>
            </div>
            <span className="badge badge-neutral">{t('preview.card3Badge')}</span>
          </div>
          <ul style={{ margin: 0, paddingLeft: '1.1rem', fontSize: '0.8rem', color: 'var(--text-secondary)', display: 'grid', gap: '0.2rem' }}>
            <li>{t('preview.card3Item1')}</li>
            <li>{t('preview.card3Item2')}</li>
            <li>{t('preview.card3Item3')}</li>
          </ul>
        </motion.div>
      </motion.div>
    </div>
  );
}

export default function ProjectsDashboardPage() {
  const navigate = useNavigate();
  const reduceMotion = useReducedMotion();
  const { t } = useLanguage();

  const [projects, setProjects] = useState([]);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('All');
  const [sortBy, setSortBy] = useState('updated_at');
  const [order, setOrder] = useState('desc');

  const [selectedId, setSelectedId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [confirmDeleteId, setConfirmDeleteId] = useState(null);
  const [deletingId, setDeletingId] = useState(null);
  const [pointer, setPointer] = useState({ x: 0, y: 0 });

  const loadProjects = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.listProjects({
        search,
        status: statusFilter,
        sort_by: sortBy,
        order,
      });
      const list = data || [];
      setProjects(list);
      setSelectedId((prev) => {
        if (prev && list.some((item) => item.id === prev)) return prev;
        return list[0]?.id ?? null;
      });
    } catch (err) {
      setError(err.message || 'Failed to load your projects.');
    } finally {
      setLoading(false);
    }
  }, [search, statusFilter, sortBy, order]);

  useEffect(() => {
    const timer = setTimeout(() => {
      loadProjects();
    }, 180);
    return () => clearTimeout(timer);
  }, [loadProjects]);

  const handleHeroPointerMove = (e) => {
    if (reduceMotion) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
    const ny = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
    setPointer({ x: Number(nx.toFixed(2)), y: Number(ny.toFixed(2)) });
  };

  const handleDelete = async (projectId) => {
    setDeletingId(projectId);
    setError('');
    try {
      await api.deleteProject(projectId);
      setProjects((prev) => {
        const remaining = prev.filter((p) => p.id !== projectId);
        if (selectedId === projectId) {
          setSelectedId(remaining[0]?.id ?? null);
        }
        return remaining;
      });
      setConfirmDeleteId(null);
    } catch (err) {
      setError(err.message || 'Failed to delete project.');
    } finally {
      setDeletingId(null);
    }
  };

  const resetFilters = () => {
    setSearch('');
    setStatusFilter('All');
    setSortBy('updated_at');
    setOrder('desc');
  };

  const selectedProject = useMemo(
    () => projects.find((p) => p.id === selectedId) || projects[0] || null,
    [projects, selectedId]
  );

  const hasActiveFilters = Boolean(search.trim()) || statusFilter !== 'All';

  return (
    <WorkspaceLayout>
      <PageTransition>
        {/* Animated Product Hero */}
        <section
          onMouseMove={handleHeroPointerMove}
          onMouseLeave={() => setPointer({ x: 0, y: 0 })}
          style={{
            position: 'relative',
            overflow: 'hidden',
            borderRadius: 'var(--radius-lg)',
            border: '1px solid var(--border-subtle)',
            background: '#FFFFFF',
            padding: 'clamp(1.6rem, 3vw, 2.5rem)',
            marginBottom: '2rem',
            boxShadow: 'var(--shadow-sheet)',
          }}
        >
          <HeroAmbientLayer />

          <div
            className="grid-asym"
            style={{
              position: 'relative',
              zIndex: 1,
              alignItems: 'center',
              gap: '2rem',
            }}
          >
            {/* Left Copy & CTA */}
            <StaggerContainer>
              <StaggerItem>
                <span
                  className="font-mono"
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '0.45rem',
                    fontSize: '0.73rem',
                    fontWeight: 600,
                    letterSpacing: '0.07em',
                    color: 'var(--accent-teal)',
                    background: 'var(--accent-teal-dim)',
                    border: '1px solid var(--accent-teal-border)',
                    padding: '0.26rem 0.65rem',
                    borderRadius: '999px',
                    marginBottom: '0.95rem',
                  }}
                >
                  <Sparkles size={12} />
                  {t('projects.heroTag')}
                </span>
              </StaggerItem>

              <StaggerItem>
                <h1
                  className="font-display"
                  style={{
                    fontSize: 'clamp(1.95rem, 3.6vw, 2.75rem)',
                    lineHeight: 1.08,
                    margin: '0 0 0.9rem',
                    color: 'var(--text-primary)',
                  }}
                >
                  {t('projects.heroHeadingStart')}{' '}
                  <span style={{ color: 'var(--accent-teal)' }}>{t('projects.heroHeadingAccent')}</span>{' '}
                  {t('projects.heroHeadingEnd')}
                </h1>
              </StaggerItem>

              <StaggerItem>
                <p
                  style={{
                    margin: '0 0 1.4rem',
                    fontSize: '0.98rem',
                    lineHeight: 1.62,
                    color: 'var(--text-secondary)',
                    maxWidth: '520px',
                  }}
                >
                  {t('projects.heroDesc')}
                </p>
              </StaggerItem>

              <StaggerItem>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.9rem', flexWrap: 'wrap', marginBottom: '1.25rem' }}>
                  <MagneticButton className="btn-primary" onClick={() => navigate('/workspace')}>
                    <FolderPlus size={16} />
                    {t('projects.createNew')}
                  </MagneticButton>
                  <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-muted)' }}>
                    {t('projects.stepsSummary')}
                  </span>
                </div>
              </StaggerItem>
            </StaggerContainer>

            {/* Right Animated Product Visualization */}
            <ProductPreviewComposition pointer={pointer} />
          </div>
        </section>

        {/* Integrated Projects Workspace */}
        <section>
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '0.85rem',
              paddingBottom: '0.95rem',
              marginBottom: '1.15rem',
              borderBottom: '1px solid var(--border-subtle)',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.65rem' }}>
              <h2
                className="font-display"
                style={{ fontSize: '1.45rem', margin: 0, color: 'var(--text-primary)' }}
              >
                {t('projects.title')}
              </h2>
              {!loading && (
                <span className="font-mono" style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  ({projects.length})
                </span>
              )}
            </div>

            {/* Integrated Search, Filter & Sort Controls */}
            <div style={{ display: 'flex', gap: '0.55rem', flexWrap: 'wrap', alignItems: 'center', flex: '1 1 460px', justifyContent: 'flex-end' }}>
              <div style={{ position: 'relative', flex: '1 1 220px', maxWidth: '300px' }}>
                <Search
                  size={14}
                  color="var(--text-muted)"
                  style={{
                    position: 'absolute',
                    left: '0.8rem',
                    top: '50%',
                    transform: 'translateY(-50%)',
                  }}
                />
                <input
                  type="text"
                  aria-label="Search projects"
                  className="input-field"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder={t('projects.searchPlaceholder')}
                  style={{
                    paddingLeft: '2.15rem',
                    paddingRight: search ? '2rem' : '0.8rem',
                    paddingBlock: '0.48rem',
                    fontSize: '0.85rem',
                  }}
                />
                {search && (
                  <button
                    type="button"
                    aria-label="Clear search"
                    onClick={() => setSearch('')}
                    style={{
                      position: 'absolute',
                      right: '0.55rem',
                      top: '50%',
                      transform: 'translateY(-50%)',
                      background: 'transparent',
                      border: 'none',
                      cursor: 'pointer',
                      color: 'var(--text-muted)',
                      display: 'inline-flex',
                      padding: '0.2rem',
                    }}
                  >
                    <X size={13} />
                  </button>
                )}
              </div>

              <select
                aria-label="Filter by stage"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="input-field filter-bar-control"
                style={{ paddingBlock: '0.48rem', fontSize: '0.84rem' }}
              >
                <option value="All">{t('projects.allStages')}</option>
                {PROJECT_STAGES.map((st) => (
                  <option key={st} value={st}>
                    {t(`status.${st}`) === `status.${st}` ? st : t(`status.${st}`)}
                  </option>
                ))}
              </select>

              <select
                aria-label="Sort projects"
                value={`${sortBy}:${order}`}
                onChange={(e) => {
                  const [s, o] = e.target.value.split(':');
                  setSortBy(s);
                  setOrder(o);
                }}
                className="input-field filter-bar-control"
                style={{ paddingBlock: '0.48rem', fontSize: '0.84rem' }}
              >
                <option value="updated_at:desc">{t('projects.sortUpdatedDesc')}</option>
                <option value="updated_at:asc">{t('projects.sortUpdatedAsc')}</option>
                <option value="created_at:desc">{t('projects.sortCreatedDesc')}</option>
                <option value="created_at:asc">{t('projects.sortCreatedAsc')}</option>
                <option value="name:asc">{t('projects.sortNameAsc')}</option>
                <option value="name:desc">{t('projects.sortNameDesc')}</option>
              </select>

              {hasActiveFilters && (
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={resetFilters}
                  style={{ padding: '0.46rem 0.78rem', fontSize: '0.8rem' }}
                >
                  {t('common.reset')}
                </button>
              )}
            </div>
          </div>

          <ErrorBanner message={error} onRetry={loadProjects} />

          {loading ? (
            <div style={{ display: 'grid', gap: '0.85rem' }}>
              <SkeletonBlock lines={2} />
              <SkeletonBlock lines={2} />
            </div>
          ) : projects.length === 0 ? (
            <div
              className="surface-panel"
              style={{
                padding: '1.35rem 1.5rem',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                flexWrap: 'wrap',
                gap: '1rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
                <div
                  style={{
                    width: 38,
                    height: 38,
                    borderRadius: 'var(--radius-sm)',
                    background: 'var(--accent-teal-dim)',
                    color: 'var(--accent-teal)',
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0,
                  }}
                >
                  <FolderOpen size={18} />
                </div>
                <div>
                  <div style={{ fontWeight: 700, fontSize: '0.96rem', color: 'var(--text-primary)' }}>
                    {hasActiveFilters ? t('projects.noMatches') : t('projects.empty')}
                  </div>
                  <div style={{ fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
                    {hasActiveFilters
                      ? t('projects.noMatchesDesc')
                      : t('projects.emptyDesc')}
                  </div>
                </div>
              </div>

              <div style={{ display: 'flex', gap: '0.55rem' }}>
                {hasActiveFilters && (
                  <button type="button" className="btn-secondary" onClick={resetFilters}>
                    {t('common.resetFilters')}
                  </button>
                )}
                <Link to="/workspace" className="btn-primary">
                  <FolderPlus size={15} />
                  {t('projects.createNew')}
                </Link>
              </div>
            </div>
          ) : (
            <div className="projects-master-detail">
              {/* Project Cards Column */}
              <div style={{ display: 'grid', gap: '0.85rem' }}>
                <AnimatePresence>
                  {projects.map((proj) => {
                    const isSelected = selectedProject?.id === proj.id;
                    const isConfirming = confirmDeleteId === proj.id;
                    const isDeleting = deletingId === proj.id;

                    return (
                      <motion.div
                        key={proj.id}
                        layout
                        initial={{ opacity: 0, y: 8 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, scale: 0.98 }}
                        transition={{ duration: 0.2, ease: editorialEase }}
                        className={`project-card${isSelected ? ' is-selected' : ''}`}
                        onClick={() => setSelectedId(proj.id)}
                        role="button"
                        tabIndex={0}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter' || e.key === ' ') {
                            e.preventDefault();
                            setSelectedId(proj.id);
                          }
                        }}
                      >
                        <div
                          style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'flex-start',
                            gap: '0.8rem',
                            marginBottom: '0.45rem',
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
                            <span className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--accent-teal)', fontWeight: 600 }}>
                              #{proj.id}
                            </span>
                            <h3 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-primary)' }}>
                              {proj.name}
                            </h3>
                          </div>
                          <StatusBadge status={proj.status} />
                        </div>

                        <p
                          style={{
                            margin: '0 0 0.8rem',
                            fontSize: '0.87rem',
                            color: 'var(--text-secondary)',
                            lineHeight: 1.5,
                          }}
                        >
                          {proj.original_description.length > 150
                            ? `${proj.original_description.slice(0, 150)}...`
                            : proj.original_description}
                        </p>

                        <div style={{ marginBottom: '0.8rem' }}>
                          <div
                            style={{
                              height: '4px',
                              borderRadius: '999px',
                              background: 'var(--bg-subtle)',
                              overflow: 'hidden',
                            }}
                          >
                            <div
                              style={{
                                width: `${proj.progress_percent}%`,
                                height: '100%',
                                background:
                                  proj.progress_percent === 100
                                    ? 'var(--accent-teal)'
                                    : 'var(--accent-coral)',
                                transition: 'width 0.35s var(--ease-editorial)',
                              }}
                            />
                          </div>
                        </div>

                        <div
                          style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            flexWrap: 'wrap',
                            gap: '0.7rem',
                            paddingTop: '0.7rem',
                            borderTop: '1px solid var(--border-subtle)',
                          }}
                        >
                          <div
                            style={{
                              display: 'flex',
                              alignItems: 'center',
                              gap: '0.85rem',
                              flexWrap: 'wrap',
                              fontSize: '0.75rem',
                              color: 'var(--text-muted)',
                            }}
                          >
                            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.28rem' }}>
                              <Calendar size={12} />
                              {t('projects.created')} {formatDate(proj.created_at)}
                            </span>
                            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.28rem' }}>
                              <Clock size={12} />
                              {t('projects.updated')} {formatDate(proj.updated_at)}
                            </span>
                            <span className="font-mono">{proj.requirements_count} {t('projects.reqsShort')}</span>
                            <span className="font-mono">{proj.responses_count} {t('projects.respShort')}</span>
                          </div>

                          <div
                            style={{ display: 'flex', gap: '0.45rem', alignItems: 'center' }}
                            onClick={(e) => e.stopPropagation()}
                          >
                            {isConfirming ? (
                              <>
                                <button
                                  type="button"
                                  className="btn-primary"
                                  disabled={isDeleting}
                                  onClick={() => handleDelete(proj.id)}
                                  style={{ padding: '0.36rem 0.78rem', fontSize: '0.75rem' }}
                                >
                                  {isDeleting ? t('projects.deleting') : t('projects.confirmDelete')}
                                </button>
                                <button
                                  type="button"
                                  className="btn-secondary"
                                  onClick={() => setConfirmDeleteId(null)}
                                  style={{ padding: '0.36rem 0.7rem', fontSize: '0.75rem' }}
                                >
                                  {t('common.cancel')}
                                </button>
                              </>
                            ) : (
                              <>
                                <button
                                  type="button"
                                  aria-label={`Delete project ${proj.name}`}
                                  className="btn-secondary"
                                  onClick={() => setConfirmDeleteId(proj.id)}
                                  style={{ padding: '0.4rem 0.6rem' }}
                                >
                                  <Trash2 size={14} color="var(--accent-coral)" />
                                </button>
                                <Link
                                  to={proj.next_route}
                                  className="btn-teal"
                                  style={{ padding: '0.42rem 0.85rem', fontSize: '0.81rem' }}
                                >
                                  {t('projects.reopen')}
                                  <ArrowRight size={14} />
                                </Link>
                              </>
                            )}
                          </div>
                        </div>
                      </motion.div>
                    );
                  })}
                </AnimatePresence>
              </div>

              {/* Interactive Project Preview */}
              {selectedProject && (
                <motion.aside
                  key={selectedProject.id}
                  initial={{ opacity: 0, y: 6 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.2, ease: editorialEase }}
                  className="surface-panel"
                  style={{
                    padding: '1.35rem',
                    position: 'sticky',
                    top: '5rem',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem', marginBottom: '0.55rem' }}>
                    <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--accent-teal)', fontWeight: 600 }}>
                      {t('projects.preview')} · #{selectedProject.id}
                    </span>
                    <StatusBadge status={selectedProject.status} />
                  </div>

                  <h3 className="font-display" style={{ fontSize: '1.22rem', margin: '0 0 0.5rem' }}>
                    {selectedProject.name}
                  </h3>

                  <p style={{ margin: '0 0 1rem', fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.55, maxHeight: '110px', overflowY: 'auto' }}>
                    {selectedProject.original_description}
                  </p>

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.5rem', marginBottom: '1rem' }}>
                    {[
                      { icon: Layers, label: t('projects.reqs'), val: selectedProject.requirements_count },
                      { icon: MessageSquare, label: t('projects.questions'), val: selectedProject.questions_count },
                      { icon: FileText, label: t('projects.responses'), val: selectedProject.responses_count },
                    ].map((m) => {
                      const Icon = m.icon;
                      return (
                        <div
                          key={m.label}
                          style={{
                            padding: '0.55rem 0.6rem',
                            borderRadius: 'var(--radius-sm)',
                            background: 'var(--bg-canvas)',
                            border: '1px solid var(--border-subtle)',
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.28rem', fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                            <Icon size={11} />
                            {m.label}
                          </div>
                          <div className="font-display" style={{ fontSize: '1.05rem', marginTop: '0.1rem' }}>
                            {m.val}
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  <div style={{ marginBottom: '1.05rem' }}>
                    <div className="font-mono" style={{ fontSize: '0.69rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                      {t('projects.stageTracker')}
                    </div>
                    <div style={{ display: 'grid', gap: '0.38rem' }}>
                      {PROJECT_STAGES.map((stage, idx) => {
                        const activeIdx = getStageIndex(selectedProject.status);
                        const isDone = idx < activeIdx || (idx === activeIdx && selectedProject.progress_percent === 100);
                        const isCurrent = idx === activeIdx && !isDone;
                        return (
                          <div
                            key={stage}
                            style={{
                              display: 'flex',
                              alignItems: 'center',
                              gap: '0.5rem',
                              fontSize: '0.78rem',
                              color: isCurrent ? 'var(--text-primary)' : isDone ? 'var(--accent-teal)' : 'var(--text-muted)',
                              fontWeight: isCurrent ? 700 : isDone ? 600 : 400,
                            }}
                          >
                            {isDone ? (
                              <CheckCircle2 size={13} color="var(--accent-teal)" />
                            ) : (
                              <span
                                style={{
                                  width: 13,
                                  height: 13,
                                  borderRadius: '999px',
                                  border: isCurrent ? '2px solid var(--accent-coral)' : '1.5px solid var(--border-medium)',
                                  background: isCurrent ? 'var(--accent-coral-dim)' : 'transparent',
                                  display: 'inline-block',
                                  flexShrink: 0,
                                }}
                              />
                            )}
                            <span>{t(`status.${stage}`) === `status.${stage}` ? stage : t(`status.${stage}`)}</span>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  <div style={{ display: 'grid', gap: '0.5rem' }}>
                    <Link to={selectedProject.next_route} className="btn-primary" style={{ width: '100%' }}>
                      {t('projects.continueStage')}
                      <ArrowRight size={15} />
                    </Link>
                    <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
                      {[
                        { label: t('projects.quickAnalysis'), path: `/projects/${selectedProject.id}/analysis` },
                        { label: t('projects.quickRequirements'), path: `/projects/${selectedProject.id}/requirements` },
                        { label: t('projects.quickQuestions'), path: `/projects/${selectedProject.id}/questions` },
                        { label: t('projects.quickForm'), path: `/projects/${selectedProject.id}/form` },
                        { label: t('projects.quickReport'), path: `/projects/${selectedProject.id}/report` },
                      ].map((link) => (
                        <Link
                          key={link.label}
                          to={link.path}
                          className="btn-secondary"
                          style={{ padding: '0.32rem 0.6rem', fontSize: '0.74rem', flex: '1 1 auto' }}
                        >
                          {link.label}
                        </Link>
                      ))}
                    </div>
                  </div>
                </motion.aside>
              )}
            </div>
          )}
        </section>
      </PageTransition>
    </WorkspaceLayout>
  );
}
