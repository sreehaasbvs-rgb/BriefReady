export function SkeletonBlock({ lines = 3 }) {
  return (
    <div className="surface-panel" style={{ padding: '1.5rem' }}>
      {Array.from({ length: lines }).map((_, index) => (
        <div
          key={index}
          className="skeleton-line"
          style={{
            height: index === 0 ? '20px' : '14px',
            width: index === 0 ? '48%' : index === lines - 1 ? '68%' : '100%',
            marginBottom: index === lines - 1 ? 0 : '0.85rem',
          }}
        />
      ))}
    </div>
  );
}
