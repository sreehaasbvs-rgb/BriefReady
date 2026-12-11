import { Link, NavLink, useLocation, useNavigate, useParams } from 'react-router-dom';
import {
  Check,
  ChevronDown,
  ChevronRight,
  FolderPlus,
  LogOut,
  Sparkles,
  User as UserIcon,
} from 'lucide-react';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { useAuth } from '@/context/AuthContext';
import { useProjectSession } from '@/hooks/useProjectSession';
import { cn } from '@/lib/utils';

const WORKFLOW_STEPS = [
  { key: 'analysis', label: 'Analysis' },
  { key: 'requirements', label: 'Requirements' },
  { key: 'questions', label: 'Questions' },
  { key: 'form', label: 'Client Form' },
  { key: 'responses', label: 'Responses' },
  { key: 'reanalysis', label: 'Reanalysis' },
  { key: 'report', label: 'Execution Report' },
];

function getInitials(name) {
  if (!name) return 'BR';
  const parts = name.trim().split(/\s+/);
  return parts
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() || '')
    .join('');
}

export function WorkspaceLayout({ children }) {
  const { projectId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const { activeProjectId } = useProjectSession(projectId);
  const effectiveId = projectId || activeProjectId;

  const currentStepIndex = WORKFLOW_STEPS.findIndex((s) =>
    location.pathname.endsWith(`/${s.key}`)
  );
  const currentStep = currentStepIndex >= 0 ? WORKFLOW_STEPS[currentStepIndex] : null;

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  return (
    <div className="flex min-h-screen flex-col bg-background text-foreground">
      {/* Top Navigation */}
      <header className="sticky top-0 z-30 border-b border-border bg-card/95 backdrop-blur-xs">
        <div className="mx-auto flex w-full max-w-[1180px] items-center justify-between gap-4 px-5 py-3">
          <div className="flex min-w-0 items-center gap-2.5">
            <Link to="/" className="inline-flex items-center gap-2 shrink-0">
              <span className="inline-flex size-7 items-center justify-center rounded-md bg-primary text-primary-foreground shadow-xs">
                <Sparkles className="size-3.5" />
              </span>
              <span className="text-[1.05rem] font-bold tracking-tight">BriefReady</span>
            </Link>

            {effectiveId && (
              <nav
                aria-label="Breadcrumb"
                className="hidden sm:flex items-center gap-1.5 overflow-hidden text-xs text-muted-foreground"
              >
                <ChevronRight className="size-3.5 shrink-0 text-muted-foreground/70" />
                <span className="font-mono text-[0.75rem]">Project #{effectiveId}</span>
                {currentStep && (
                  <>
                    <ChevronRight className="size-3.5 shrink-0 text-muted-foreground/70" />
                    <span className="truncate font-semibold text-foreground">
                      {currentStep.label}
                    </span>
                  </>
                )}
              </nav>
            )}
          </div>

          <div className="flex items-center gap-2">
            <Button variant="outline" size="sm" asChild className="bg-card">
              <Link to="/workspace">
                <FolderPlus className="size-3.5" />
                New Brief
              </Link>
            </Button>

            {user && (
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="outline" size="sm" className="gap-2 bg-card pl-1.5 pr-2.5">
                    <Avatar className="size-5">
                      <AvatarFallback className="bg-accent text-[10px] font-semibold text-accent-foreground">
                        {getInitials(user.full_name)}
                      </AvatarFallback>
                    </Avatar>
                    <span className="hidden sm:inline text-xs font-medium">
                      {user.full_name.split(' ')[0]}
                    </span>
                    <ChevronDown className="size-3.5 text-muted-foreground" />
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end" className="w-52">
                  <DropdownMenuLabel className="font-normal">
                    <div className="flex flex-col space-y-0.5">
                      <p className="text-sm font-semibold leading-none">{user.full_name}</p>
                      <p className="truncate text-xs text-muted-foreground">{user.email}</p>
                    </div>
                  </DropdownMenuLabel>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem asChild>
                    <Link to="/profile" className="cursor-pointer">
                      <UserIcon className="size-4" />
                      Profile & Session
                    </Link>
                  </DropdownMenuItem>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem
                    onClick={handleLogout}
                    className="cursor-pointer text-destructive focus:text-destructive"
                  >
                    <LogOut className="size-4" />
                    Log out
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            )}
          </div>
        </div>

        {/* Mobile Stepper */}
        {effectiveId && (
          <div className="mx-auto flex w-full max-w-[1180px] gap-1.5 overflow-x-auto px-5 pb-2.5 lg:hidden">
            {WORKFLOW_STEPS.map((step, idx) => (
              <NavLink
                key={step.key}
                to={`/projects/${effectiveId}/${step.key}`}
                className={({ isActive }) =>
                  cn(
                    'inline-flex items-center gap-1 whitespace-nowrap rounded-md border px-2.5 py-1 text-xs font-medium transition-colors',
                    isActive
                      ? 'border-primary bg-primary text-primary-foreground font-semibold'
                      : 'border-border bg-secondary/70 text-muted-foreground hover:bg-secondary hover:text-foreground'
                  )
                }
              >
                {idx < currentStepIndex && <Check className="size-3" />}
                {step.label}
              </NavLink>
            ))}
          </div>
        )}
      </header>

      {/* Main Content + Desktop Sidebar */}
      <div
        className={cn(
          'mx-auto w-full max-w-[1180px] flex-1 px-5 py-8 pb-16',
          effectiveId ? 'grid grid-cols-1 items-start gap-8 lg:grid-cols-[224px_minmax(0,1fr)]' : ''
        )}
      >
        {effectiveId && (
          <aside className="hidden lg:block sticky top-18">
            <Card className="gap-2 border-border bg-card py-3 shadow-xs">
              <div className="px-4 pt-0.5 pb-1 font-mono text-[0.7rem] tracking-wider text-muted-foreground">
                PROJECT #{effectiveId}
              </div>
              <CardContent className="px-2">
                <nav aria-label="Sidebar project navigation" className="grid gap-1">
                  {WORKFLOW_STEPS.map((step, idx) => {
                    const isCompleted = currentStepIndex > idx;
                    return (
                      <NavLink
                        key={step.key}
                        to={`/projects/${effectiveId}/${step.key}`}
                        className={({ isActive }) =>
                          cn(
                            'flex items-center justify-between rounded-md px-2.5 py-2 text-sm transition-colors',
                            isActive
                              ? 'bg-accent font-semibold text-accent-foreground'
                              : 'font-medium text-muted-foreground hover:bg-secondary/70 hover:text-foreground'
                          )
                        }
                      >
                        <span>{step.label}</span>
                        {isCompleted && <Check className="size-3.5 text-foreground" />}
                      </NavLink>
                    );
                  })}
                </nav>
              </CardContent>
            </Card>
          </aside>
        )}

        <main className="min-w-0">{children}</main>
      </div>
    </div>
  );
}
