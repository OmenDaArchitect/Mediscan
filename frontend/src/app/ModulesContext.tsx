import { createContext, useContext, type ReactNode } from "react";
import { useApiResource, type ApiResource } from "../hooks/useApiResource";
import { fetchModules, fetchSystemStatus } from "../services/systemApi";
import type { ModuleInfo, SystemStatus } from "../types/api";

interface PlatformData {
  modules: ApiResource<ModuleInfo[]>;
  status: ApiResource<SystemStatus>;
}

const PlatformContext = createContext<PlatformData | null>(null);

/** Loads the backend status and module catalogue once and shares them with every page. */
export function PlatformProvider({ children }: { children: ReactNode }) {
  const modules = useApiResource(fetchModules);
  const status = useApiResource(fetchSystemStatus);
  return <PlatformContext.Provider value={{ modules, status }}>{children}</PlatformContext.Provider>;
}

export function usePlatform(): PlatformData {
  const value = useContext(PlatformContext);
  if (!value) throw new Error("usePlatform must be used inside <PlatformProvider>");
  return value;
}
