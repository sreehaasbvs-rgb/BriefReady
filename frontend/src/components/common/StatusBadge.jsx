export function StatusBadge({ status }) {
  const normalized = String(status || '').toLowerCase();

  if (
    [
      'supported',
      'confirmed',
      'confirmed by client',
      'approved',
      'completed',
      'active',
      'requirements reviewed',
      'questions approved',
      'client form generated',
      'responses received',
      'reanalysis completed',
      'execution report generated',
    ].includes(normalized)
  ) {
    return (
      <span className="badge badge-teal">
        <span style={{ width: 6, height: 6, borderRadius: '999px', background: 'currentColor', flexShrink: 0 }} />
        {status}
      </span>
    );
  }
  if (
    [
      'needs review',
      'pending',
      'unclear',
      'ai recommendation',
      'rejected',
      'unsupported',
      'inactive',
      'analysis completed',
      'awaiting client response',
    ].includes(normalized)
  ) {
    return (
      <span className="badge badge-coral">
        <span style={{ width: 6, height: 6, borderRadius: '999px', background: 'currentColor', flexShrink: 0 }} />
        {status}
      </span>
    );
  }
  return <span className="badge badge-neutral">{status}</span>;
}
