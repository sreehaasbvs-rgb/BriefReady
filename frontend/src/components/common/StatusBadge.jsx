import { useLanguage } from '../../context/LanguageContext';

export function StatusBadge({ status }) {
  const { t } = useLanguage();
  const normalized = String(status || '').toLowerCase();
  const key = `status.${status}`;
  const label = t(key) === key ? status : t(key);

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
        {label}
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
        {label}
      </span>
    );
  }
  return <span className="badge badge-neutral">{label}</span>;
}
