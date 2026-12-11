import { motion } from 'framer-motion';
import { Sparkles } from 'lucide-react';
import { editorialEase } from '../motion/MotionPrimitives';

export function BrandedLoader({ label = 'Loading BriefReady...' }) {
  return (
    <div
      style={{
        minHeight: '45vh',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '0.9rem',
        padding: '2rem',
      }}
    >
      <motion.div
        animate={{ opacity: [0.65, 1, 0.65], scale: [0.97, 1.03, 0.97] }}
        transition={{ duration: 1.5, repeat: Infinity, ease: editorialEase }}
        style={{
          width: 44,
          height: 44,
          borderRadius: 'var(--radius-md)',
          background: 'var(--accent-teal-dim)',
          border: '1px solid var(--accent-teal-border)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'var(--accent-teal)',
        }}
      >
        <Sparkles size={19} />
      </motion.div>
      <span className="font-mono" style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
        {label}
      </span>
    </div>
  );
}
