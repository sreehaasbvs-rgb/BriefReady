import { useLanguage } from '../../context/LanguageContext';

const STATUS_CANONICAL = {
  supported: 'Supported',
  'needs review': 'Needs Review',
  unsupported: 'Unsupported',
  approved: 'Approved',
  pending: 'Pending',
  rejected: 'Rejected',
  confirmed: 'Confirmed',
  'confirmed by client': 'Confirmed by Client',
  completed: 'Completed',
  active: 'Active',
  inactive: 'Inactive',
  'in progress': 'In Progress',
  submitted: 'Submitted',
  draft: 'Draft',
  'analysis completed': 'Analysis completed',
  'requirements reviewed': 'Requirements reviewed',
  'questions approved': 'Questions approved',
  'client form generated': 'Client form generated',
  'awaiting client response': 'Awaiting client response',
  'responses received': 'Responses received',
  'reanalysis completed': 'Reanalysis completed',
  'execution report generated': 'Execution report generated',
  'ai recommendation': 'AI Recommendation',
};

export function StatusBadge({ status }) {
  const { t } = useLanguage();
  const normalized = String(status || '').toLowerCase();
  const canonical = STATUS_CANONICAL[normalized] || status;
  const key = `status.${canonical}`;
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
