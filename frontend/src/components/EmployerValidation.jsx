import React, { useState } from "react";
import { ShieldCheck, Download } from "lucide-react";
import { skillPulseApi } from "../services/api";

export default function EmployerValidation() {
  const [form, setForm] = useState({
    employer_name: "Tata AutoComp Systems",
    district_name: "Pune",
    sector: "EV & Automotive",
    skill_name: "Battery Management System",
    demand_weight_override: 2.0,
    is_critical_shortage: true,
    equipment_gap_note: "Need CAN Bus Analyzers & HV Insulated Toolkits in ITI labs",
  });
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await skillPulseApi.validateEmployer({
        ...form,
        demand_weight_override: Number(form.demand_weight_override),
      });
      setResponse(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleExportCsv = async () => {
    try {
      const plan = await skillPulseApi.getDistrictPlan(form.district_name);
      const rows = [
        ["District", "Division", "Annual Seats", "Active Jobs", "Top Roles", "Critical Shortages"],
        [
          plan.district_name,
          plan.division,
          plan.annual_training_seats,
          plan.active_job_postings,
          plan.top_in_demand_roles.map((r) => `${r.role} (${r.openings})`).join("; "),
          plan.critical_skill_shortages.map((s) => `${s.skill} (${s.mentions})`).join("; "),
        ],
      ];
      const csv = rows.map((r) => r.map((v) => `"${String(v).replace(/"/g, '""')}"`).join(",")).join("\n");
      const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${plan.district_name}_Action_Plan.csv`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
      <form
        onSubmit={handleSubmit}
        className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4"
      >
        <h2 className="flex items-center gap-2 text-base font-semibold text-slate-800">
          <ShieldCheck className="h-4 w-4 text-indigo-600" />
          Industry Partner Skill & Lab Validation
        </h2>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <input
            type="text"
            value={form.employer_name}
            onChange={(e) => setForm({ ...form, employer_name: e.target.value })}
            placeholder="Employer Name"
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm"
          />
          <input
            type="text"
            value={form.district_name}
            onChange={(e) => setForm({ ...form, district_name: e.target.value })}
            placeholder="District"
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm"
          />
          <input
            type="text"
            value={form.skill_name}
            onChange={(e) => setForm({ ...form, skill_name: e.target.value })}
            placeholder="Skill Name"
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm"
          />
          <input
            type="number"
            step="0.1"
            min="0.1"
            max="5.0"
            value={form.demand_weight_override}
            onChange={(e) => setForm({ ...form, demand_weight_override: e.target.value })}
            placeholder="Urgency Weight (0.1 - 5.0)"
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm"
          />
        </div>

        <textarea
          rows={3}
          value={form.equipment_gap_note}
          onChange={(e) => setForm({ ...form, equipment_gap_note: e.target.value })}
          placeholder="Equipment or lab gap notes..."
          className="w-full rounded-lg border border-slate-200 p-3 text-sm"
        />

        <div className="flex flex-wrap gap-3">
          <button
            type="submit"
            disabled={loading}
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            {loading ? "Recalculating..." : "Submit Validation & Recalculate"}
          </button>

          <button
            type="button"
            onClick={handleExportCsv}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          >
            <Download className="h-4 w-4" />
            Export District Action Plan (CSV)
          </button>
        </div>

        {error && (
          <div className="rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-700">
            {error}
          </div>
        )}
      </form>

      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 className="text-base font-semibold text-slate-800">Real-Time Recalculation Result</h3>
        {!response ? (
          <p className="mt-4 text-sm text-slate-500">
            Submit an industry validation on the left to override skill demand weights and immediately recalculate the district&apos;s curriculum alignment score.
          </p>
        ) : (
          <div className="mt-4 space-y-3 text-sm">
            <div className="rounded-lg bg-emerald-50 p-3 text-emerald-800">
              Validation #{response.validation_id} recorded for <strong>{response.employer_name}</strong> ({response.district_name}).
            </div>
            {response.updated_alignment_score !== null && (
              <div className="rounded-lg border border-slate-200 p-4">
                <div className="text-xs text-slate-500">
                  Updated Alignment Score ({response.updated_course_code})
                </div>
                <div className="mt-1 text-3xl font-bold text-indigo-600">
                  {response.updated_alignment_score} / 100
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
