import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Check, Loader2, LogOut } from 'lucide-react';
import { toast } from 'sonner';
import { api } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { PageTransition } from '@/components/motion/MotionPrimitives';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { useAuth } from '@/context/AuthContext';
import { WorkspaceLayout } from '@/layouts/WorkspaceLayout';

export default function ProfilePage() {
  const { user, setUser, logout } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  const handleSave = async (e) => {
    e.preventDefault();
    setError('');
    setSaved(false);
    if (fullName.trim().length < 2) {
      setError('Full name must be at least 2 characters.');
      return;
    }
    setSaving(true);
    try {
      const updated = await api.updateMe(fullName.trim());
      setUser(updated);
      setSaved(true);
      toast.success('Profile updated');
    } catch (err) {
      setError(err.message || 'Failed to update profile.');
    } finally {
      setSaving(false);
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  return (
    <WorkspaceLayout>
      <PageTransition>
        <div className="mx-auto max-w-[780px]">
          <span className="font-mono text-xs tracking-wider text-primary">
            ACCOUNT SETTINGS
          </span>
          <h1 className="font-display mt-1 mb-6 text-3xl">Profile & Session</h1>

          <ErrorBanner message={error} />

          <Card className="mb-6 border-border bg-card shadow-xs">
            <CardHeader>
              <CardTitle>Personal details</CardTitle>
              <CardDescription>
                Update how your name appears in your BriefReady workspace.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSave} className="grid max-w-[460px] gap-4">
                <div className="grid gap-2">
                  <Label htmlFor="profile-name">Full name</Label>
                  <Input
                    id="profile-name"
                    type="text"
                    value={fullName}
                    onChange={(e) => {
                      setFullName(e.target.value);
                      setSaved(false);
                    }}
                  />
                </div>

                <div className="grid gap-2">
                  <Label htmlFor="profile-email">Email address</Label>
                  <Input
                    id="profile-email"
                    type="text"
                    disabled
                    value={user?.email || ''}
                    className="bg-secondary text-muted-foreground"
                  />
                </div>

                <div>
                  <Button type="submit" disabled={saving}>
                    {saving ? (
                      <Loader2 className="size-4 animate-spin" />
                    ) : saved ? (
                      <Check className="size-4" />
                    ) : null}
                    {saving ? 'Saving...' : saved ? 'Saved' : 'Save Changes'}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>

          <Card className="border-border bg-card shadow-xs">
            <CardContent className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <h2 className="text-base font-semibold">Sign out</h2>
                <p className="text-sm text-muted-foreground">
                  Revoke your current session token on this device.
                </p>
              </div>
              <Button type="button" variant="outline" onClick={handleLogout}>
                <LogOut className="size-4" />
                Log out
              </Button>
            </CardContent>
          </Card>
        </div>
      </PageTransition>
    </WorkspaceLayout>
  );
}
