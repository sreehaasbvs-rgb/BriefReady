import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import { ArrowRight, Check, Edit3, Plus, Trash2, X } from 'lucide-react';
import { toast } from 'sonner';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { SkeletonBlock } from '@/components/common/SkeletonBlock';
import { StatusBadge } from '@/components/common/StatusBadge';
import { PageTransition, editorialEase } from '@/components/motion/MotionPrimitives';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { WorkspaceLayout } from '@/layouts/WorkspaceLayout';

const FIELD_TYPES = [
  'Short text',
  'Long text',
  'Single choice',
  'Multiple choice',
  'Yes/No',
];

export default function QuestionEditorPage() {
  const { projectId } = useParams();
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [editingId, setEditingId] = useState(null);
  const [editingText, setEditingText] = useState('');
  const [editingType, setEditingType] = useState('Short text');
  const [editingOptionsText, setEditingOptionsText] = useState('');

  const [newQuestionText, setNewQuestionText] = useState('');
  const [newQuestionReason, setNewQuestionReason] = useState('');
  const [newQuestionType, setNewQuestionType] = useState('Short text');
  const [newOptionsText, setNewOptionsText] = useState('');
  const [busyId, setBusyId] = useState(null);

  const loadQuestions = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.getQuestions(projectId);
      setQuestions(res || []);
    } catch (err) {
      setError(err.message || 'Failed to load clarification questions.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadQuestions();
  }, [loadQuestions]);

  const parseOptions = (raw) =>
    raw
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);

  const handleStatusChange = async (questionId, status) => {
    setBusyId(questionId);
    setError('');
    try {
      const updated = await api.updateQuestionStatus(projectId, questionId, status);
      setQuestions((prev) => prev.map((q) => (q.id === questionId ? updated : q)));
      toast.success(`Question #${questionId} marked ${status}`);
    } catch (err) {
      setError(err.message || 'Failed to update question status.');
    } finally {
      setBusyId(null);
    }
  };

  const handleSaveEdit = async (questionId) => {
    const trimmed = editingText.trim();
    if (!trimmed) {
      setError('Question text cannot be empty.');
      return;
    }
    const isChoice = editingType === 'Single choice' || editingType === 'Multiple choice';
    const parsedOptions = isChoice ? parseOptions(editingOptionsText) : null;
    if (isChoice && (!parsedOptions || parsedOptions.length === 0)) {
      setError('Please provide at least one comma-separated option for choice questions.');
      return;
    }

    setBusyId(questionId);
    setError('');
    try {
      const updated = await api.editQuestion(projectId, questionId, {
        question_text: trimmed,
        field_type: editingType,
        options: parsedOptions,
      });
      setQuestions((prev) => prev.map((q) => (q.id === questionId ? updated : q)));
      setEditingId(null);
      toast.success('Question updated');
    } catch (err) {
      setError(err.message || 'Failed to save question edit.');
    } finally {
      setBusyId(null);
    }
  };

  const handleDelete = async (questionId) => {
    setBusyId(questionId);
    setError('');
    try {
      await api.deleteQuestion(projectId, questionId);
      setQuestions((prev) => prev.filter((q) => q.id !== questionId));
      toast.success('Question deleted');
    } catch (err) {
      setError(err.message || 'Failed to delete question.');
    } finally {
      setBusyId(null);
    }
  };

  const handleAddCustom = async (e) => {
    e.preventDefault();
    const trimmed = newQuestionText.trim();
    if (!trimmed) {
      setError('Please enter question text before adding.');
      return;
    }
    const isChoice = newQuestionType === 'Single choice' || newQuestionType === 'Multiple choice';
    const parsedOptions = isChoice ? parseOptions(newOptionsText) : null;
    if (isChoice && (!parsedOptions || parsedOptions.length === 0)) {
      setError('Please provide comma-separated options for choice questions.');
      return;
    }

    setBusyId('new');
    setError('');
    try {
      const created = await api.addCustomQuestion(projectId, {
        question_text: trimmed,
        reason: newQuestionReason.trim() || 'Added by freelancer',
        field_type: newQuestionType,
        options: parsedOptions,
      });
      setQuestions((prev) => [...prev, created]);
      setNewQuestionText('');
      setNewQuestionReason('');
      setNewOptionsText('');
      toast.success('Custom question added');
    } catch (err) {
      setError(err.message || 'Failed to add custom question.');
    } finally {
      setBusyId(null);
    }
  };

  const approvedCount = questions.filter((q) => q.status === 'Approved').length;

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div className="mb-7 flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="font-mono text-xs tracking-wider text-primary">
              FREELANCER CURATION
            </span>
            <h1 className="font-display mt-1 text-3xl sm:text-4xl">
              Review & Approve Questions
            </h1>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <StatusBadge status={`${approvedCount} Approved`} />
            <Button asChild>
              <Link to={`/projects/${projectId}/form`}>
                Build Client Form
                <ArrowRight className="size-4" />
              </Link>
            </Button>
          </div>
        </div>

        <ErrorBanner message={error} onRetry={loadQuestions} />

        {/* Add Custom Question */}
        <Card className="mb-7 border-border bg-card shadow-sm">
          <CardHeader className="pb-2">
            <CardTitle className="text-base">Add Custom Clarification Question</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleAddCustom} className="grid gap-3">
              <Input
                type="text"
                value={newQuestionText}
                onChange={(e) => setNewQuestionText(e.target.value)}
                placeholder="e.g., How would you like customers to receive updates?"
                className="bg-white"
              />
              <div className="flex flex-wrap gap-3">
                <Select value={newQuestionType} onValueChange={setNewQuestionType}>
                  <SelectTrigger aria-label="New question field type" className="w-[180px] bg-white">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {FIELD_TYPES.map((t) => (
                      <SelectItem key={t} value={t}>
                        {t}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>

                <Input
                  type="text"
                  value={newQuestionReason}
                  onChange={(e) => setNewQuestionReason(e.target.value)}
                  placeholder="Reason (optional)"
                  className="min-w-[200px] flex-1 bg-white"
                />

                <Button type="submit" variant="outline" disabled={busyId === 'new'} className="bg-card">
                  <Plus className="size-4" />
                  Add Question
                </Button>
              </div>

              {(newQuestionType === 'Single choice' || newQuestionType === 'Multiple choice') && (
                <Input
                  type="text"
                  value={newOptionsText}
                  onChange={(e) => setNewOptionsText(e.target.value)}
                  placeholder="Comma-separated options (e.g., Email, SMS, WhatsApp, Not sure yet, Other)"
                  className="bg-white"
                />
              )}
            </form>
          </CardContent>
        </Card>

        {loading ? (
          <div className="grid gap-4">
            <SkeletonBlock lines={3} />
            <SkeletonBlock lines={3} />
          </div>
        ) : questions.length === 0 ? (
          <Card className="border-border bg-card shadow-xs">
            <CardContent className="text-sm text-muted-foreground">
              No clarification questions yet. Add one above to get started.
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-3.5">
            <AnimatePresence>
              {questions.map((q) => {
                const isEditing = editingId === q.id;
                const isBusy = busyId === q.id;
                return (
                  <motion.div
                    key={q.id}
                    layout
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -6 }}
                    transition={{ duration: 0.25, ease: editorialEase }}
                  >
                    <Card className="border-border bg-card shadow-xs">
                      <CardContent className="space-y-3">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <span className="font-mono text-xs text-muted-foreground">
                              Q#{q.id}
                            </span>
                            <Badge variant="secondary" className="rounded-md">
                              {q.field_type || 'Short text'}
                            </Badge>
                          </div>
                          <StatusBadge status={q.status} />
                        </div>

                        {isEditing ? (
                          <div className="grid gap-2.5">
                            <Input
                              type="text"
                              value={editingText}
                              onChange={(e) => setEditingText(e.target.value)}
                              className="bg-white"
                            />
                            <div className="flex flex-wrap gap-2.5">
                              <Select value={editingType} onValueChange={setEditingType}>
                                <SelectTrigger className="w-[180px] bg-white">
                                  <SelectValue />
                                </SelectTrigger>
                                <SelectContent>
                                  {FIELD_TYPES.map((t) => (
                                    <SelectItem key={t} value={t}>
                                      {t}
                                    </SelectItem>
                                  ))}
                                </SelectContent>
                              </Select>

                              {(editingType === 'Single choice' ||
                                editingType === 'Multiple choice') && (
                                <Input
                                  type="text"
                                  value={editingOptionsText}
                                  onChange={(e) => setEditingOptionsText(e.target.value)}
                                  placeholder="Comma-separated options"
                                  className="min-w-[220px] flex-1 bg-white"
                                />
                              )}
                            </div>
                            <div className="flex gap-2">
                              <Button
                                type="button"
                                size="sm"
                                disabled={isBusy}
                                onClick={() => handleSaveEdit(q.id)}
                              >
                                Save
                              </Button>
                              <Button
                                type="button"
                                size="sm"
                                variant="outline"
                                onClick={() => setEditingId(null)}
                              >
                                Cancel
                              </Button>
                            </div>
                          </div>
                        ) : (
                          <>
                            <p className="text-[0.98rem] font-medium text-foreground">
                              {q.question_text}
                            </p>
                            {q.options && q.options.length > 0 && (
                              <div className="flex flex-wrap gap-1.5">
                                {q.options.map((opt) => (
                                  <Badge key={opt} variant="outline" className="rounded-md text-xs">
                                    {opt}
                                  </Badge>
                                ))}
                              </div>
                            )}
                          </>
                        )}

                        <p className="text-xs text-muted-foreground">Reason: {q.reason}</p>

                        <div className="flex flex-wrap gap-2 pt-1">
                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            disabled={isBusy}
                            onClick={() => handleStatusChange(q.id, 'Approved')}
                          >
                            <Check className="size-3.5 text-foreground" />
                            Approve
                          </Button>

                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            disabled={isBusy}
                            onClick={() => handleStatusChange(q.id, 'Rejected')}
                          >
                            <X className="size-3.5 text-destructive" />
                            Reject
                          </Button>

                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            disabled={isBusy}
                            onClick={() => {
                              setEditingId(q.id);
                              setEditingText(q.question_text);
                              setEditingType(q.field_type || 'Short text');
                              setEditingOptionsText((q.options || []).join(', '));
                            }}
                          >
                            <Edit3 className="size-3.5" />
                            Edit
                          </Button>

                          <Button
                            type="button"
                            size="sm"
                            variant="outline"
                            disabled={isBusy}
                            onClick={() => handleDelete(q.id)}
                            className="text-destructive hover:text-destructive"
                          >
                            <Trash2 className="size-3.5" />
                            Delete
                          </Button>
                        </div>
                      </CardContent>
                    </Card>
                  </motion.div>
                );
              })}
            </AnimatePresence>
          </div>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
