import { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { editorialEase } from '../motion/MotionPrimitives';

export function HeroAmbientLayer() {
  const containerRef = useRef(null);

  useEffect(() => {
    if (window.matchMedia('(pointer: coarse)').matches) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    const el = containerRef.current;
    if (!el) return;

    let rafId = null;
    const handleMove = (e) => {
      if (rafId) return;
      rafId = requestAnimationFrame(() => {
        const rect = el.getBoundingClientRect();
        const x = ((e.clientX - rect.left) / rect.width) * 100;
        const y = ((e.clientY - rect.top) / rect.height) * 100;
        el.style.setProperty('--mx', `${x.toFixed(1)}%`);
        el.style.setProperty('--my', `${y.toFixed(1)}%`);
        rafId = null;
      });
    };

    window.addEventListener('pointermove', handleMove, { passive: true });
    return () => {
      window.removeEventListener('pointermove', handleMove);
      if (rafId) cancelAnimationFrame(rafId);
    };
  }, []);

  return (
    <div
      ref={containerRef}
      aria-hidden="true"
      style={{
        position: 'absolute',
        inset: 0,
        overflow: 'hidden',
        pointerEvents: 'none',
        zIndex: 0,
        '--mx': '50%',
        '--my': '35%',
      }}
    >
      {/* Subtle Architectural Grid with Radial Fade */}
      <div
        className="bg-grid-pattern"
        style={{
          position: 'absolute',
          inset: 0,
          maskImage: 'radial-gradient(ellipse 75% 65% at 50% 35%, #000 35%, transparent 100%)',
          WebkitMaskImage: 'radial-gradient(ellipse 75% 65% at 50% 35%, #000 35%, transparent 100%)',
        }}
      />

      {/* Low-Opacity Coral & Petrol Teal Ambient Mesh + Gentle Cursor Spotlight */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'radial-gradient(560px circle at var(--mx) var(--my), rgba(231, 123, 91, 0.085), transparent 65%), ' +
            'radial-gradient(620px circle at 16% 18%, rgba(23, 107, 104, 0.08), transparent 60%), ' +
            'radial-gradient(520px circle at 86% 24%, rgba(231, 123, 91, 0.075), transparent 60%)',
        }}
      />

      {/* Abstract Flowing SVG Connecting Contours */}
      <svg
        viewBox="0 0 1200 520"
        fill="none"
        preserveAspectRatio="none"
        style={{
          position: 'absolute',
          top: '4%',
          left: 0,
          width: '100%',
          height: '480px',
          opacity: 0.45,
        }}
      >
        <motion.path
          d="M-40 260 C 240 120, 440 380, 720 210 C 960 65, 1080 280, 1240 170"
          stroke="#176B68"
          strokeOpacity="0.18"
          strokeWidth="1.5"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: 1 }}
          transition={{ duration: 1.4, ease: editorialEase }}
        />
        <motion.path
          d="M-40 340 C 280 420, 520 140, 820 290 C 1020 390, 1120 220, 1240 280"
          stroke="#E77B5B"
          strokeOpacity="0.22"
          strokeWidth="1.5"
          strokeDasharray="5 6"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: 1 }}
          transition={{ duration: 1.6, delay: 0.15, ease: editorialEase }}
        />
      </svg>
    </div>
  );
}

export function AuthBrandVisuals() {
  return (
    <div
      aria-hidden="true"
      style={{
        position: 'absolute',
        inset: 0,
        overflow: 'hidden',
        pointerEvents: 'none',
        zIndex: 0,
      }}
    >
      {/* Subtle Light Grid on Deep Petrol Teal */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage:
            'linear-gradient(to right, rgba(250, 248, 243, 0.06) 1px, transparent 1px), ' +
            'linear-gradient(to bottom, rgba(250, 248, 243, 0.06) 1px, transparent 1px)',
          backgroundSize: '40px 40px',
        }}
      />
      {/* Warm Coral & Deep Teal Ambient Glows */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'radial-gradient(540px circle at 88% 14%, rgba(231, 123, 91, 0.24), transparent 62%), ' +
            'radial-gradient(460px circle at 12% 88%, rgba(250, 248, 243, 0.1), transparent 60%), ' +
            'radial-gradient(380px circle at 30% 20%, rgba(255, 255, 255, 0.06), transparent 55%)',
        }}
      />
      {/* Subtle Abstract Geometric Rings */}
      <div
        style={{
          position: 'absolute',
          top: '-110px',
          right: '-110px',
          width: '340px',
          height: '340px',
          borderRadius: '999px',
          border: '1px solid rgba(250, 248, 243, 0.1)',
          boxShadow: 'inset 0 0 60px rgba(231, 123, 91, 0.08)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          bottom: '-140px',
          left: '-90px',
          width: '320px',
          height: '320px',
          borderRadius: '999px',
          border: '1px dashed rgba(250, 248, 243, 0.12)',
        }}
      />
      {/* Flowing Abstract SVG Line */}
      <svg
        viewBox="0 0 600 600"
        fill="none"
        preserveAspectRatio="none"
        style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', opacity: 0.5 }}
      >
        <motion.path
          d="M-30 460 C 140 310, 260 510, 420 320 C 510 210, 560 120, 640 80"
          stroke="#E77B5B"
          strokeOpacity="0.4"
          strokeWidth="1.5"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: 1 }}
          transition={{ duration: 1.2, ease: editorialEase }}
        />
        <motion.path
          d="M-30 180 C 160 280, 310 90, 490 220 C 560 270, 610 240, 640 200"
          stroke="#FAF8F3"
          strokeOpacity="0.16"
          strokeWidth="1.2"
          strokeDasharray="4 6"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: 1 }}
          transition={{ duration: 1.4, delay: 0.15, ease: editorialEase }}
        />
      </svg>
    </div>
  );
}
