import { motion } from 'framer-motion';

export const editorialEase = [0.22, 1, 0.36, 1];

export function PageTransition({ children, className = '' }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -6 }}
      transition={{ duration: 0.32, ease: editorialEase }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

export function StaggerContainer({ children, className = '', delay = 0.04, style = {} }) {
  return (
    <motion.div
      initial="hidden"
      animate="visible"
      variants={{
        hidden: {},
        visible: {
          transition: {
            staggerChildren: delay,
          },
        },
      }}
      className={className}
      style={style}
    >
      {children}
    </motion.div>
  );
}

export function StaggerItem({ children, className = '' }) {
  return (
    <motion.div
      variants={{
        hidden: { opacity: 0, y: 12 },
        visible: {
          opacity: 1,
          y: 0,
          transition: { duration: 0.36, ease: editorialEase },
        },
      }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

export function TiltCard({ children, className = '', style = {} }) {
  return (
    <motion.div
      whileHover={{ y: -3 }}
      transition={{ duration: 0.24, ease: editorialEase }}
      style={style}
      className={className}
    >
      {children}
    </motion.div>
  );
}
