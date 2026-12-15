import { BrowserRouter, Route, Routes } from "react-router";
import { ToastProvider } from "../components/shared/Toast";
import { AppShell } from "../layouts/AppShell";
import { AnalysisPage } from "../pages/AnalysisPage";
import { DashboardPage } from "../pages/DashboardPage";
import { HistoryPage } from "../pages/HistoryPage";
import { ModulePage } from "../pages/ModulePage";
import { NotFoundPage } from "../pages/NotFoundPage";
import { PlatformProvider } from "./ModulesContext";

export function App() {
  return (
    <PlatformProvider>
      <ToastProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<AppShell />}>
              <Route index element={<DashboardPage />} />
              <Route path="modules/:moduleId" element={<ModulePage />} />
              <Route path="history" element={<HistoryPage />} />
              <Route path="history/:analysisId" element={<AnalysisPage />} />
              <Route path="*" element={<NotFoundPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </ToastProvider>
    </PlatformProvider>
  );
}
