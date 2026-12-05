import { useCallback, useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import { CheckCircle2, Loader2, Send, Sparkles } from 'lucide-react';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { SkeletonBlock } from '@/components/common/SkeletonBlock';
import { PageTransition, editorialEase } from '@/components/motion/MotionPrimitives';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Progress } from '@/components/ui/progress';
import { Textarea } from '@/components/ui/textarea';
import { cn } from '@/lib/utils';

export default function PublicClientFormPage() {
  const { token } = useParams();
  const [form, setForm] = useState(null);
  const [answers, setAnswers] = useState({});
  const [otherTexts, setOtherTexts] = useState({});
  const [additionalDetails, setAdditionalDetails] = useState({});

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [submittedInfo, setSubmittedInfo] = useState(null);
  const [error, setError] = useState('');

  const loadForm = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getPublicForm(token);
      setForm(data);
    } catch (err) {
      setError(err.message || 'This clarification form link is unavailable.');
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    loadForm();
  }, [loadForm]);

  const setAnswer = (questionId, value) => {
    setAnswers((prev) => ({ ...prev, [questionId]: value }));
  };

  const toggleMultiOption = (questionId, option) => {
    setAnswers((prev) => {
      const current = Array.isArray(prev[questionId]) ? prev[questionId] : [];
      const exists = current.includes(option);
      const next = exists
        ? current.filter((o) => o !== option)
        : [...current, option];
      return { ...prev, [questionId]: next };
    });
  };

  const questions = form?.questions || [];
  const isQuestionAnswered = (q) => {
    const val = answers[q.question_id];
    if (typeof val === 'boolean') return true;
    if (Array.isArray(val)) {
      if (val.length === 0) return false;
      if (val.includes('Other') && !(otherTexts[q.question_id] || '').trim()) return false;
      return true;
    }
    if (typeof val === 'string' && val.trim().length > 0) {
      if (val === 'Other' && !(otherTexts[q.question_id] || '').trim()) return false;
      return true;
    }
    return false;
  };

  const answeredCount = questions.filter(isQuestionAnswered).length;
  const progressPct = questions.length
    ? Math.round((answeredCount / questions.length) * 100)
    : 0;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (answeredCount < questions.length) {
      setError('Please complete all questions (including any "Other" details) before submitting.');
      return;
    }

    setSubmitting(true);
    try {
      const payload = questions.map((q) => ({
        question_id: q.question_id,
        answer: answers[q.question_id],
        other_text: otherTexts[q.question_id]?.trim() || null,
        additional_details: additionalDetails[q.question_id]?.trim() || null,
      }));
      const res = await api.submitPublicForm(token, payload);
      setSubmittedInfo(res);
    } catch (err) {
      setError(err.message || 'Failed to submit your responses.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PageTransition>
      <div className="min-h-screen bg-background py-10 pb-20">
        <div className="mx-auto w-full max-w-[820px] px-4">
          <div className="mb-8 flex items-center gap-2.5">
            <span className="inline-flex size-7 items-center justify-center rounded-md bg-primary text-primary-foreground shadow-xs">
              <Sparkles className="size-3.5" />
            </span>
            <span className="font-display text-lg">BriefReady</span>
            <Badge variant="secondary" className="ml-1 rounded-md">
              Client Clarification
            </Badge>
          </div>

          <ErrorBanner message={error} />

          {loading ? (
            <div className="grid gap-4">
              <SkeletonBlock lines={3} />
              <SkeletonBlock lines={4} />
            </div>
          ) : submittedInfo ? (
            <motion.div
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.36, ease: editorialEase }}
            >
              <Card className="border-border bg-card py-10 text-center shadow-sm">
                <CardContent className="space-y-3">
                  <CheckCircle2 className="mx-auto size-11 text-primary" />
                  <h1 className="font-display text-3xl">
                    Thank you! Responses recorded.
                  </h1>
                  <p className="mx-auto max-w-[460px] text-sm leading-relaxed text-muted-foreground">
                    {submittedInfo.message} ({submittedInfo.submitted_count} answer(s)
                    saved). Your freelancer can now finalize your project execution plan.
                  </p>
                </CardContent>
              </Card>
            </motion.div>
          ) : form ? (
            <form onSubmit={handleSubmit}>
              <Card className="mb-6 border-border bg-card shadow-sm">
                <CardHeader>
                  <CardTitle className="font-display text-2xl sm:text-3xl">
                    {form.title}
                  </CardTitle>
                  <CardDescription className="text-[0.96rem] leading-relaxed">
                    {form.introduction}
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div className="flex items-center justify-between text-xs text-muted-foreground">
                    <span>Completion Progress</span>
                    <span className="font-mono">
                      {answeredCount} / {questions.length} ({progressPct}%)
                    </span>
                  </div>
                  <Progress value={progressPct} className="h-2" />
                </CardContent>
              </Card>

              <div className="mb-7 grid gap-4">
                {questions.map((q) => {
                  const currentVal = answers[q.question_id];
                  const hasOptions = Array.isArray(q.options) && q.options.length > 0;
                  const showOtherInput =
                    currentVal === 'Other' ||
                    (Array.isArray(currentVal) && currentVal.includes('Other'));

                  return (
                    <motion.div
                      key={q.question_id}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.3, ease: editorialEase }}
                    >
                      <Card className="border-border bg-card shadow-xs">
                        <CardContent className="space-y-3.5">
                          <div className="flex items-center justify-between">
                            <span className="font-mono text-xs text-primary">
                              QUESTION {q.display_order}
                            </span>
                            <Badge variant="secondary" className="rounded-md">
                              {q.field_type}
                            </Badge>
                          </div>

                          <Label
                            htmlFor={`q-${q.question_id}`}
                            className="block text-base font-medium leading-snug text-foreground"
                          >
                            {q.question_text}
                          </Label>

                          {q.field_type === 'Yes/No' ? (
                            <div className="flex gap-2.5">
                              {[
                                { label: 'Yes', value: true },
                                { label: 'No', value: false },
                              ].map((opt) => {
                                const selected = currentVal === opt.value;
                                return (
                                  <Button
                                    key={opt.label}
                                    type="button"
                                    variant={selected ? 'default' : 'outline'}
                                    onClick={() => setAnswer(q.question_id, opt.value)}
                                    className="px-6"
                                  >
                                    {opt.label}
                                  </Button>
                                );
                              })}
                            </div>
                          ) : q.field_type === 'Single choice' && hasOptions ? (
                            <div className="grid gap-2">
                              {q.options.map((opt) => {
                                const selected = currentVal === opt;
                                return (
                                  <button
                                    key={opt}
                                    type="button"
                                    onClick={() => setAnswer(q.question_id, opt)}
                                    className={cn(
                                      'w-full rounded-md border px-3.5 py-2.5 text-left text-sm transition-colors',
                                      selected
                                        ? 'border-primary bg-accent font-semibold text-foreground'
                                        : 'border-input bg-white font-normal text-foreground hover:bg-secondary/60'
                                    )}
                                  >
                                    {opt}
                                  </button>
                                );
                              })}
                            </div>
                          ) : q.field_type === 'Multiple choice' && hasOptions ? (
                            <div className="flex flex-wrap gap-2">
                              {q.options.map((opt) => {
                                const selected =
                                  Array.isArray(currentVal) && currentVal.includes(opt);
                                return (
                                  <Button
                                    key={opt}
                                    type="button"
                                    size="sm"
                                    variant={selected ? 'default' : 'outline'}
                                    onClick={() => toggleMultiOption(q.question_id, opt)}
                                  >
                                    {opt}
                                  </Button>
                                );
                              })}
                            </div>
                          ) : q.field_type === 'Long text' ? (
                            <Textarea
                              id={`q-${q.question_id}`}
                              rows={4}
                              value={typeof currentVal === 'string' ? currentVal : ''}
                              onChange={(e) => setAnswer(q.question_id, e.target.value)}
                              placeholder="Share your details here..."
                              className="bg-white"
                            />
                          ) : (
                            <Input
                              id={`q-${q.question_id}`}
                              type="text"
                              value={typeof currentVal === 'string' ? currentVal : ''}
                              onChange={(e) => setAnswer(q.question_id, e.target.value)}
                              placeholder="Type your answer..."
                              className="bg-white"
                            />
                          )}

                          {showOtherInput && (
                            <Input
                              type="text"
                              value={otherTexts[q.question_id] || ''}
                              onChange={(e) =>
                                setOtherTexts((prev) => ({
                                  ...prev,
                                  [q.question_id]: e.target.value,
                                }))
                              }
                              placeholder="Please specify your 'Other' preference..."
                              className="bg-white"
                            />
                          )}

                          <Input
                            type="text"
                            value={additionalDetails[q.question_id] || ''}
                            onChange={(e) =>
                              setAdditionalDetails((prev) => ({
                                ...prev,
                                [q.question_id]: e.target.value,
                              }))
                            }
                            placeholder="Optional additional notes..."
                            className="bg-background text-xs"
                          />
                        </CardContent>
                      </Card>
                    </motion.div>
                  );
                })}
              </div>

              <Button type="submit" size="lg" disabled={submitting}>
                {submitting ? (
                  <Loader2 className="size-4 animate-spin" />
                ) : (
                  <Send className="size-4" />
                )}
                {submitting ? 'Submitting Responses...' : 'Submit Clarification Answers'}
              </Button>
            </form>
          ) : null}
        </div>
      </div>
    </PageTransition>
  );
}
