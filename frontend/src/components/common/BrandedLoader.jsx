import { motion } from 'framer-motion';
import { Sparkles } from 'lucide-react';
import { editorialEase } from '@/components/motion/MotionPrimitives';

export function BrandedLoader({ label = 'Loading BriefReady...' }) {
  return (
    <div className="flex min-h-[45vh] flex-col items-center justify-center gap-3.5 p-8">
      <motion.div
        animate={{ opacity: [0.65, 1, 0.65], scale: [0.97, 1.03, 0.97] }}
        transition={{ duration: 1.5, repeat: Infinity, ease: editorialEase }}
        className="flex size-11 items-center justify-center rounded-xl border border-[#F5C7B8] bg-[#FDF1ED] text-primary shadow-xs"
      >
        <Sparkles className="size-5" />
      </motion.div>
      <span className="font-mono text-xs text-muted-foreground">{label}</span>
    </div>
  );
}
