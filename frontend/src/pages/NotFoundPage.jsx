import { Link } from 'react-router-dom';
import { ArrowLeft, FileQuestion } from 'lucide-react';
import { PageTransition } from '@/components/motion/MotionPrimitives';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';

export default function NotFoundPage() {
  return (
    <PageTransition>
      <div className="flex min-h-screen items-center justify-center bg-background p-6">
        <Card className="w-full max-w-[460px] border-border bg-card text-center shadow-sm">
          <CardContent className="space-y-4 py-6">
            <div className="mx-auto flex size-11 items-center justify-center rounded-xl border border-[#F5C7B8] bg-[#FDF1ED] text-primary">
              <FileQuestion className="size-5" />
            </div>
            <div className="font-mono text-xs tracking-wider text-muted-foreground">
              ERROR 404
            </div>
            <h1 className="font-display text-3xl">Page not found</h1>
            <p className="text-sm leading-relaxed text-muted-foreground">
              The workspace page or link you requested does not exist or may have moved.
            </p>
            <div className="flex flex-wrap justify-center gap-3 pt-2">
              <Button variant="outline" asChild>
                <Link to="/">
                  <ArrowLeft className="size-4" />
                  Home
                </Link>
              </Button>
              <Button asChild>
                <Link to="/workspace">Open Workspace</Link>
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </PageTransition>
  );
}
