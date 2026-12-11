import { useEffect, useState } from 'react';

const STORAGE_KEY = 'briefready_active_project_id';
const RECENT_KEY = 'briefready_recent_projects';

function readRecentProjects() {
  try {
    const raw = localStorage.getItem(RECENT_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function useProjectSession(routeProjectId) {
  const [activeProjectId, setActiveProjectId] = useState(() => {
    if (routeProjectId) return String(routeProjectId);
    return localStorage.getItem(STORAGE_KEY) || '';
  });
  const [recentProjects, setRecentProjects] = useState(readRecentProjects);

  useEffect(() => {
    if (routeProjectId) {
      const next = String(routeProjectId);
      setActiveProjectId(next);
      localStorage.setItem(STORAGE_KEY, next);
    }
  }, [routeProjectId]);

  const saveProjectId = (id, snippet = '') => {
    const strId = String(id);
    setActiveProjectId(strId);
    localStorage.setItem(STORAGE_KEY, strId);

    const existing = readRecentProjects().filter((p) => String(p.id) !== strId);
    const entry = {
      id: strId,
      snippet: snippet ? snippet.trim().slice(0, 90) : `Project #${strId}`,
      updatedAt: new Date().toISOString(),
    };
    const nextRecent = [entry, ...existing].slice(0, 5);
    localStorage.setItem(RECENT_KEY, JSON.stringify(nextRecent));
    setRecentProjects(nextRecent);
  };

  return { activeProjectId, recentProjects, saveProjectId };
}
