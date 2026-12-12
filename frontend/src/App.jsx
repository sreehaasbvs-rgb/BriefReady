import { lazy, Suspense } from 'react';
import { BrowserRouter, Route, Routes, useLocation } from 'react-router-dom';
import { AnimatePresence, MotionConfig } from 'framer-motion';
import { BrandedLoader } from './components/common/BrandedLoader';
import { ProtectedRoute, PublicOnlyRoute } from './components/common/ProtectedRoute';
import { AuthProvider } from './context/AuthContext';
import { LanguageProvider } from './context/LanguageContext';

const LanguageSelectPage = lazy(() => import('./pages/LanguageSelectPage'));
const LandingPage = lazy(() => import('./pages/LandingPage'));
const LoginPage = lazy(() => import('./pages/LoginPage'));
const SignupPage = lazy(() => import('./pages/SignupPage'));
const ProfilePage = lazy(() => import('./pages/ProfilePage'));
const ProjectsDashboardPage = lazy(() => import('./pages/ProjectsDashboardPage'));
const WorkspacePage = lazy(() => import('./pages/WorkspacePage'));
const AnalysisDashboardPage = lazy(() => import('./pages/AnalysisDashboardPage'));
const RequirementReviewPage = lazy(() => import('./pages/RequirementReviewPage'));
const QuestionEditorPage = lazy(() => import('./pages/QuestionEditorPage'));
const FormGenerationPage = lazy(() => import('./pages/FormGenerationPage'));
const PublicClientFormPage = lazy(() => import('./pages/PublicClientFormPage'));
const ClientResponsesPage = lazy(() => import('./pages/ClientResponsesPage'));
const ReanalysisPage = lazy(() => import('./pages/ReanalysisPage'));
const ExecutionReportPage = lazy(() => import('./pages/ExecutionReportPage'));
const NotFoundPage = lazy(() => import('./pages/NotFoundPage'));

function AppRoutes() {
  const location = useLocation();

  return (
    <Suspense fallback={<BrandedLoader />}>
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route path="/select-language" element={<LanguageSelectPage />} />
          <Route
            path="/"
            element={
              <PublicOnlyRoute>
                <LoginPage />
              </PublicOnlyRoute>
            }
          />
          <Route path="/home" element={<LandingPage />} />
          <Route
            path="/login"
            element={
              <PublicOnlyRoute>
                <LoginPage />
              </PublicOnlyRoute>
            }
          />
          <Route
            path="/signup"
            element={
              <PublicOnlyRoute>
                <SignupPage />
              </PublicOnlyRoute>
            }
          />
                <Route
                  path="/profile"
                  element={
                    <ProtectedRoute>
                      <ProfilePage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/projects"
                  element={
                    <ProtectedRoute>
                      <ProjectsDashboardPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/workspace"
                  element={
                    <ProtectedRoute>
                      <WorkspacePage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/projects/:projectId/analysis"
                  element={
                    <ProtectedRoute>
                      <AnalysisDashboardPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/projects/:projectId/requirements"
                  element={
                    <ProtectedRoute>
                      <RequirementReviewPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/projects/:projectId/questions"
                  element={
                    <ProtectedRoute>
                      <QuestionEditorPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/projects/:projectId/form"
                  element={
                    <ProtectedRoute>
                      <FormGenerationPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/projects/:projectId/responses"
                  element={
                    <ProtectedRoute>
                      <ClientResponsesPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/projects/:projectId/reanalysis"
                  element={
                    <ProtectedRoute>
                      <ReanalysisPage />
                    </ProtectedRoute>
                  }
                />
                <Route
                  path="/projects/:projectId/report"
                  element={
                    <ProtectedRoute>
                      <ExecutionReportPage />
                    </ProtectedRoute>
                  }
                />
                {/* Public Client Clarification Form — No authentication required */}
                <Route path="/client/form/:token" element={<PublicClientFormPage />} />
                <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </AnimatePresence>
    </Suspense>
  );
}

export default function App() {
  return (
    <MotionConfig reducedMotion="user">
      <LanguageProvider>
        <AuthProvider>
          <BrowserRouter>
            <AppRoutes />
          </BrowserRouter>
        </AuthProvider>
      </LanguageProvider>
    </MotionConfig>
  );
}
