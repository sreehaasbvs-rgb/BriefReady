import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowRight, ChevronDown, ChevronUp, Quote } from 'lucide-react';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { SkeletonBlock } from '@/components/common/SkeletonBlock';
import { StatusBadge } from '@/components/common/StatusBadge';
import { PageTransition } from '@/components/motion/MotionPrimitives';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { WorkspaceLayout } from '@/layouts/WorkspaceLayout';

export default function RequirementReviewPage() {
  const { projectId } = useParams();
  const [requirements, setRequirements] = useState([]);
  const [categoryFilter, setCategoryFilter] = useState('All');
  const [statusFilter, setStatusFilter] = useState('All');
  const [expandedIds, setExpandedIds] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await api.getProjectAnalysis(projectId);
      setRequirements(res.requirements || []);
    } catch (err) {
      setError(err.message || 'Failed to load requirements.');
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const toggleExpand = (id) => {
    setExpandedIds((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const filtered = requirements.filter((req) => {
    const matchCategory = categoryFilter === 'All' || req.category === categoryFilter;
    const matchStatus = statusFilter === 'All' || req.validation_status === statusFilter;
    return matchCategory && matchStatus;
  });

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
          <div>
            <span className="font-mono text-xs tracking-wider text-primary">
              REQUIREMENT VERIFICATION
            </span>
            <h1 className="font-display mt-1 text-3xl sm:text-4xl">
              Extracted Requirements
            </h1>
          </div>

          <Button asChild>
            <Link to={`/projects/${projectId}/questions`}>
              Review Questions
              <ArrowRight className="size-4" />
            </Link>
          </Button>
        </div>

        <ErrorBanner message={error} onRetry={loadData} />

        {/* Filter Bar */}
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <Tabs value={categoryFilter} onValueChange={setCategoryFilter}>
            <TabsList className="bg-secondary">
              {['All', 'Functional', 'Non-functional', 'Unclear'].map((cat) => (
                <TabsTrigger key={cat} value={cat} className="text-xs sm:text-sm">
                  {cat}
                </TabsTrigger>
              ))}
            </TabsList>
          </Tabs>

          <Select value={statusFilter} onValueChange={setStatusFilter}>
            <SelectTrigger aria-label="Filter by validation status" className="w-[175px] bg-card">
              <SelectValue placeholder="All Statuses" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="All">All Statuses</SelectItem>
              <SelectItem value="Supported">Supported</SelectItem>
              <SelectItem value="Needs Review">Needs Review</SelectItem>
              <SelectItem value="Unsupported">Unsupported</SelectItem>
            </SelectContent>
          </Select>
        </div>

        {loading ? (
          <SkeletonBlock lines={4} />
        ) : filtered.length === 0 ? (
          <Card className="border-border bg-card shadow-xs">
            <CardContent className="text-sm text-muted-foreground">
              No requirements match the selected filters.
            </CardContent>
          </Card>
        ) : (
          <Card className="overflow-hidden border-border bg-card py-0 shadow-xs">
            <div className="divide-y divide-border">
              {filtered.map((req) => {
                const isExpanded = Boolean(expandedIds[req.id]);
                return (
                  <div key={req.id} className="p-4 sm:px-5">
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <div className="flex min-w-0 flex-1 items-baseline gap-2.5">
                        <span className="font-mono text-xs shrink-0 text-muted-foreground">
                          REQ-{String(req.id).padStart(3, '0')}
                        </span>
                        <span className="text-[0.94rem] font-medium text-foreground">
                          {req.requirement_text}
                        </span>
                      </div>

                      <div className="flex flex-wrap items-center gap-2">
                        <Badge variant="secondary" className="rounded-md font-medium">
                          {req.category}
                        </Badge>
                        <StatusBadge status={req.validation_status} />
                        <Button
                          type="button"
                          variant="outline"
                          size="xs"
                          onClick={() => toggleExpand(req.id)}
                          className="bg-card"
                        >
                          {isExpanded ? (
                            <ChevronUp className="size-3.5" />
                          ) : (
                            <ChevronDown className="size-3.5" />
                          )}
                          Evidence
                        </Button>
                      </div>
                    </div>

                    {isExpanded && (
                      <div className="mt-3 rounded-md border border-border bg-secondary/70 px-3.5 py-3 text-sm text-muted-foreground">
                        <div className="mb-1 flex items-center gap-1.5 font-mono text-[0.7rem] tracking-wider text-muted-foreground">
                          <Quote className="size-3" />
                          <span>SOURCE EVIDENCE</span>
                        </div>
                        <p className="text-foreground">“{req.supporting_evidence}”</p>
                        {req.validation_reason && (
                          <p className="mt-1 text-xs text-muted-foreground">
                            {req.validation_reason}
                          </p>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </Card>
        )}
      </PageTransition>
    </WorkspaceLayout>
  );
}
