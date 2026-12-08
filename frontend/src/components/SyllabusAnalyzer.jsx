import React, { useState } from "react";
import { FileUp, Sparkles, CheckCircle2, XCircle, Wrench } from "lucide-react";
import { skillPulseApi } from "../services/api";

const SAMPLE_SYLLABUS = `Course: MSBTE Diploma in Computer & EV Systems (CO5I)
Module 1: Python Programming, SQL, and Relational Databases.
Module 2: Embedded C, CAN Bus fundamentals, and Battery Management System diagnostics.
Lab Equipment: Desktop Workstations, Manual Lathe, Vernier Calipers.`;

export default function SyllabusAnalyzer() {
  const [courseTitle, setCourseTitle] = useState("MSBTE Diploma in Computer & EV Systems");
  const [districtName, setDistrictName] = useState("Pune");
  const [sector, setSector] = useState("EV & Automotive");
  const [syllabusText, setSyllabusText] = useState("");
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const fd = new FormData();
      fd.append("course_title", courseTitle);
      fd.append("district_name", districtName);
      fd.append("sector", sector);
      if (file) {
        fd.append("file", file);
      } else {
        fd.append("syllabus_text", syllabusText || SAMPLE_SYLLABUS);
      }
      const data = await skillPulseApi.analyzeSyllabus(fd);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <form
        onSubmit={handleAnalyze}
        className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4"
      >
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="flex items-center gap-2 text-base font-semibold text-slate-800">
            <FileUp className="h-4 w-4 text-indigo-600" />
            NQR / MSBTE / University Syllabus Analyzer
          </h2>
          <button
            type="button"
            onClick={() => setSyllabusText(SAMPLE_SYLLABUS)}
            className="rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100"
          >
            Load Sample MSBTE/NQR Syllabus
          </button>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <input
            type="text"
            value={courseTitle}
            onChange={(e) => setCourseTitle(e.target.value)}
            placeholder="Course Title"
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm"
          />
          <select
            value={districtName}
            onChange={(e) => setDistrictName(e.target.value)}
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm"
          >
            <option value="Pune">Pune</option>
            <option value="Mumbai">Mumbai</option>
            <option value="Nagpur">Nagpur</option>
            <option value="Nashik">Nashik</option>
            <option value="Chhatrapati Sambhajinagar">Chhatrapati Sambhajinagar</option>
            <option value="Thane">Thane</option>
          </select>
          <select
            value={sector}
            onChange={(e) => setSector(e.target.value)}
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm"
          >
            <option value="EV & Automotive">EV & Automotive</option>
            <option value="IT & Software">IT & Software</option>
            <option value="Advanced Manufacturing">Advanced Manufacturing</option>
            <option value="Renewable Energy">Renewable Energy</option>
          </select>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          <textarea
            rows={4}
            value={syllabusText}
            onChange={(e) => setSyllabusText(e.target.value)}
            placeholder="Paste syllabus text here or upload a PDF..."
            className="rounded-lg border border-slate-200 p-3 text-sm"
          />
          <div className="flex flex-col justify-center rounded-lg border-2 border-dashed border-slate-200 p-4 text-center">
            <input
              type="file"
              accept=".pdf,.txt"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="text-sm text-slate-600"
            />
            <p className="mt-1 text-xs text-slate-400">
              Supports NCVET NQR QPs, MSBTE, and B.Tech syllabus PDFs
            </p>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
        >
          <Sparkles className="h-4 w-4" />
          {loading ? "Analyzing with ESCO + NLP..." : "Run Live Gap Analysis"}
        </button>
      </form>

      {error && (
        <div className="rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {result && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs text-slate-500">Curriculum Alignment Score</div>
              <div className="mt-1 text-3xl font-bold text-indigo-600">
                {result.alignment_score} / 100
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs text-slate-500">ML Obsolescence Status</div>
              <div className="mt-1 text-lg font-bold text-amber-600">
                {result.obsolescence_status}
              </div>
            </div>
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div className="text-xs text-slate-500">Extracted Skills & Equipment</div>
              <div className="mt-1 text-sm font-semibold text-slate-700">
                {result.extracted_skills.length} skills, {result.extracted_equipment.length} tools
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <h3 className="mb-3 flex items-center gap-2 text-sm font-semibold text-emerald-700">
                <CheckCircle2 className="h-4 w-4" /> Matched Market Skills
              </h3>
              <div className="flex flex-wrap gap-2">
                {result.matched_skills.map((s) => (
                  <span key={s} className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-700">
                    {s}
                  </span>
                ))}
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <h3 className="mb-3 flex items-center gap-2 text-sm font-semibold text-rose-700">
                <XCircle className="h-4 w-4" /> Missing High-Demand Skills
              </h3>
              <div className="space-y-2">
                {result.missing_skills.slice(0, 6).map((m) => (
                  <div key={m.skill} className="flex justify-between rounded bg-rose-50 px-3 py-1.5 text-xs">
                    <span className="font-semibold text-rose-800">{m.skill}</span>
                    <span className="text-rose-600">{m.demand_share_pct}% job share</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
            <h3 className="text-sm font-semibold text-slate-800">
              Generated Bloom&apos;s Taxonomy Course Outcomes (COs)
            </h3>
            <div className="space-y-2">
              {result.generated_cos.map((co) => (
                <div key={co.co_code} className="rounded-lg border border-slate-100 bg-slate-50 p-3 text-sm">
                  <div className="flex items-center gap-2">
                    <span className="rounded bg-indigo-600 px-2 py-0.5 text-xs font-bold text-white">
                      {co.co_code}
                    </span>
                    <span className="rounded bg-indigo-100 px-2 py-0.5 text-xs font-semibold text-indigo-700">
                      {co.bloom_level}
                    </span>
                    <span className="text-xs text-slate-500">{co.evidence_citation}</span>
                  </div>
                  <p className="mt-1 text-slate-700">{co.statement}</p>
                </div>
              ))}
            </div>

            {result.equipment_gaps.length > 0 && (
              <div className="pt-2">
                <h4 className="flex items-center gap-1.5 text-xs font-semibold uppercase text-slate-500">
                  <Wrench className="h-3.5 w-3.5" /> Recommended Lab Equipment Upgrades
                </h4>
                <div className="mt-2 flex flex-wrap gap-2">
                  {result.equipment_gaps.map((eq) => (
                    <span key={eq} className="rounded bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-800">
                      {eq}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
