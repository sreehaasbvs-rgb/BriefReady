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
    return <span className="badge badge-teal">{status}</span>;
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
    return <span className="badge badge-coral">{status}</span>;
  }
  return <span className="badge badge-neutral">{status}</span>;
}
