import { useEffect, useState } from 'react';

const STORAGE_KEY = 'briefready_active_project_id';

export function useProjectSession(routeProjectId) {
  const [activeProjectId, setActiveProjectId] = useState(() => {
    if (routeProjectId) return String(routeProjectId);
    return localStorage.getItem(STORAGE_KEY) || '';
  });

  useEffect(() => {
    if (routeProjectId) {
      const next = String(routeProjectId);
      setActiveProjectId(next);
      localStorage.setItem(STORAGE_KEY, next);
    }
  }, [routeProjectId]);

  const saveProjectId = (id) => {
    const strId = String(id);
    setActiveProjectId(strId);
    localStorage.setItem(STORAGE_KEY, strId);
  };

  return { activeProjectId, saveProjectId };
}
