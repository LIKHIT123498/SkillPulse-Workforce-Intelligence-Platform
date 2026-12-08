import React, { useEffect, useState } from "react";
import { MapPin, Search, Building2, GraduationCap, Briefcase, AlertTriangle } from "lucide-react";
import { skillPulseApi } from "../services/api";

const HUB_HIGHLIGHTS = new Set([
  "Pune",
  "Mumbai",
  "Nagpur",
  "Nashik",
  "Chhatrapati Sambhajinagar",
  "Thane",
  "Kolhapur",
]);

export default function DistrictIntelligence() {
  const [districts, setDistricts] = useState([]);
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState("Pune");
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    skillPulseApi
      .getDistricts()
      .then((data) => {
        setDistricts(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  useEffect(() => {
    if (!selected) return;
    skillPulseApi
      .getDistrictPlan(selected)
      .then(setPlan)
      .catch((err) => setError(err.message));
  }, [selected]);

  const filtered = districts.filter(
    (d) =>
      d.name.toLowerCase().includes(query.toLowerCase()) ||
      d.division.toLowerCase().includes(query.toLowerCase())
  );

  const activeDistrict = districts.find((d) => d.name === selected);

  return (
    <div className="space-y-6">
      {error && (
        <div className="rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Left: 36-District Selector */}
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-semibold text-slate-800">
              <MapPin className="h-4 w-4 text-indigo-600" />
              Maharashtra 36 Districts
            </h2>
            <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700">
              {filtered.length} shown
            </span>
          </div>

          <div className="relative mb-3">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search district or division..."
              className="w-full rounded-lg border border-slate-200 py-2 pl-9 pr-3 text-sm focus:border-indigo-500 focus:outline-none"
            />
          </div>

          {loading ? (
            <p className="py-6 text-center text-sm text-slate-500">Loading districts...</p>
          ) : (
            <div className="max-h-96 space-y-1.5 overflow-y-auto pr-1">
              {filtered.map((d) => (
                <button
                  key={d.name}
                  onClick={() => setSelected(d.name)}
                  className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm transition ${
                    selected === d.name
                      ? "bg-indigo-600 text-white"
                      : "bg-slate-50 text-slate-700 hover:bg-slate-100"
                  }`}
                >
                  <div>
                    <span className="font-medium">{d.name}</span>
                    {HUB_HIGHLIGHTS.has(d.name) && (
                      <span
                        className={`ml-2 rounded px-1.5 py-0.5 text-[10px] font-semibold ${
                          selected === d.name
                            ? "bg-indigo-500 text-white"
                            : "bg-amber-100 text-amber-800"
                        }`}
                      >
                        HUB
                      </span>
                    )}
                    <div
                      className={`text-xs ${
                        selected === d.name ? "text-indigo-100" : "text-slate-500"
                      }`}
                    >
                      {d.division} Division
                    </div>
                  </div>
                  <span className="text-xs font-semibold">
                    {d.annual_training_seats.toLocaleString()} seats
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Right: District Capacity vs. Demand & Action Plan */}
        <div className="space-y-6 lg:col-span-2">
          {activeDistrict && (
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="flex items-center gap-2 text-xs text-slate-500">
                  <Building2 className="h-4 w-4 text-indigo-600" /> MSMEs
                </div>
                <div className="mt-1 text-xl font-bold text-slate-800">
                  {activeDistrict.msme_count.toLocaleString()}
                </div>
              </div>
              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="flex items-center gap-2 text-xs text-slate-500">
                  <GraduationCap className="h-4 w-4 text-emerald-600" /> ITIs / Seats
                </div>
                <div className="mt-1 text-xl font-bold text-slate-800">
                  {activeDistrict.iti_count} / {activeDistrict.annual_training_seats.toLocaleString()}
                </div>
              </div>
              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="flex items-center gap-2 text-xs text-slate-500">
                  <Briefcase className="h-4 w-4 text-amber-600" /> Active Jobs
                </div>
                <div className="mt-1 text-xl font-bold text-slate-800">
                  {activeDistrict.active_job_postings}
                </div>
              </div>
              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="flex items-center gap-2 text-xs text-slate-500">
                  <AlertTriangle className="h-4 w-4 text-rose-600" /> Youth Unemp.
                </div>
                <div className="mt-1 text-xl font-bold text-slate-800">
                  {activeDistrict.youth_unemployment_rate}%
                </div>
              </div>
            </div>
          )}

          {plan && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
                <div>
                  <h3 className="text-lg font-bold text-slate-800">
                    {plan.district_name} District Capacity & Modernization Plan
                  </h3>
                  <p className="text-xs text-slate-500">
                    Industrial Clusters: {plan.industrial_clusters.join(" • ")}
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                <div>
                  <h4 className="mb-2 text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Top In-Demand Roles
                  </h4>
                  <div className="space-y-2">
                    {plan.top_in_demand_roles.map((r) => (
                      <div key={r.role} className="flex items-center justify-between rounded bg-slate-50 px-3 py-2 text-sm">
                        <span className="font-medium text-slate-700">{r.role}</span>
                        <span className="rounded bg-indigo-100 px-2 py-0.5 text-xs font-semibold text-indigo-700">
                          {r.openings} openings
                        </span>
                      </div>
                    ))}
                  </div>
                </div>

                <div>
                  <h4 className="mb-2 text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Critical Skill Shortages
                  </h4>
                  <div className="space-y-2">
                    {plan.critical_skill_shortages.map((s) => (
                      <div key={s.skill} className="space-y-1">
                        <div className="flex justify-between text-xs font-medium text-slate-700">
                          <span>{s.skill}</span>
                          <span>{s.mentions} mentions</span>
                        </div>
                        <div className="h-2 w-full rounded-full bg-slate-100">
                          <div
                            className="h-2 rounded-full bg-indigo-600"
                            style={{ width: `${Math.min(100, s.mentions * 20)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 gap-4 border-t border-slate-100 pt-3 md:grid-cols-2">
                <div>
                  <h4 className="mb-1 text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Trainer Upskilling (FDP)
                  </h4>
                  <ul className="list-disc space-y-1 pl-4 text-xs text-slate-600">
                    {plan.trainer_recommendations.map((t, i) => (
                      <li key={i}>{t}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <h4 className="mb-1 text-xs font-semibold uppercase tracking-wider text-slate-500">
                    Lab & Equipment Upgrades
                  </h4>
                  <ul className="list-disc space-y-1 pl-4 text-xs text-slate-600">
                    {plan.equipment_recommendations.map((eq, i) => (
                      <li key={i}>{eq}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
