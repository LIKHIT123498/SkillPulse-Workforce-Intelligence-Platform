import React, { useState } from "react";
import { RefreshCw, MapPin, FileText, Activity, ShieldCheck } from "lucide-react";
import DistrictIntelligence from "./components/DistrictIntelligence";
import SyllabusAnalyzer from "./components/SyllabusAnalyzer";
import ObsolescenceMatrix from "./components/ObsolescenceMatrix";
import EmployerValidation from "./components/EmployerValidation";
import { skillPulseApi } from "./services/api";

const TABS = [
  { id: "districts", label: "District Intelligence", icon: MapPin },
  { id: "syllabus", label: "Syllabus Analyzer & CO Diff", icon: FileText },
  { id: "matrix", label: "Obsolescence Matrix", icon: Activity },
  { id: "employer", label: "Employer Validation", icon: ShieldCheck },
];

export default function App() {
  const [activeTab, setActiveTab] = useState("districts");
  const [syncing, setSyncing] = useState(false);
  const [syncMsg, setSyncMsg] = useState("");

  const handleSync = async () => {
    setSyncing(true);
    setSyncMsg("");
    try {
      const res = await skillPulseApi.syncEtl();
      setSyncMsg(
        `Synced: ${res.districts_inserted} districts, ${res.jobs_inserted} jobs, ${res.embeddings_synced} ESCO embeddings`
      );
    } catch (err) {
      setSyncMsg(`Sync error: ${err.message}`);
    } finally {
      setSyncing(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900">
              SkillPulse <span className="text-indigo-600">Maharashtra</span>
            </h1>
            <p className="text-xs text-slate-500">
              SIH 26134 • Labour-Market Intelligence & Curriculum Alignment Platform
            </p>
          </div>

          <div className="flex items-center gap-3">
            {syncMsg && <span className="text-xs font-medium text-emerald-700">{syncMsg}</span>}
            <button
              onClick={handleSync}
              disabled={syncing}
              className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${syncing ? "animate-spin" : ""}`} />
              {syncing ? "Syncing Datasets..." : "Sync Real Datasets"}
            </button>
          </div>
        </div>

        <div className="mx-auto flex max-w-7xl gap-1 overflow-x-auto px-4">
          {TABS.map((tab) => {
            const Icon = tab.icon;
            const active = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`inline-flex items-center gap-2 border-b-2 px-4 py-3 text-sm font-medium transition ${
                  active
                    ? "border-indigo-600 text-indigo-600"
                    : "border-transparent text-slate-600 hover:text-slate-900"
                }`}
              >
                <Icon className="h-4 w-4" />
                {tab.label}
              </button>
            );
          })}
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6">
        {activeTab === "districts" && <DistrictIntelligence />}
        {activeTab === "syllabus" && <SyllabusAnalyzer />}
        {activeTab === "matrix" && <ObsolescenceMatrix />}
        {activeTab === "employer" && <EmployerValidation />}
      </main>
    </div>
  );
}
