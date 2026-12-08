import React, { useEffect, useState } from "react";
import { Activity } from "lucide-react";
import { skillPulseApi } from "../services/api";

const STATUS_COLORS = {
  "High Growth / Expand Seats": { dot: "#10b981", badge: "bg-emerald-100 text-emerald-800" },
  "Needs Curriculum Revision": { dot: "#f59e0b", badge: "bg-amber-100 text-amber-800" },
  Oversupplied: { dot: "#3b82f6", badge: "bg-blue-100 text-blue-800" },
  "Obsolete / Retire": { dot: "#ef4444", badge: "bg-rose-100 text-rose-800" },
};

export default function ObsolescenceMatrix() {
  const [courses, setCourses] = useState([]);
  const [hovered, setHovered] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    skillPulseApi
      .getCoursesMatrix()
      .then((data) => {
        setCourses(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return (
    <div className="space-y-6">
      {error && (
        <div className="rounded-lg border border-red-300 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <h2 className="flex items-center gap-2 text-base font-semibold text-slate-800">
            <Activity className="h-4 w-4 text-indigo-600" />
            Course Obsolescence & Supply-Demand Quadrant Matrix
          </h2>
          <div className="flex flex-wrap gap-2 text-xs">
            {Object.entries(STATUS_COLORS).map(([label, style]) => (
              <span key={label} className={`rounded-full px-2.5 py-0.5 font-medium ${style.badge}`}>
                {label}
              </span>
            ))}
          </div>
        </div>

        {loading ? (
          <p className="py-8 text-center text-sm text-slate-500">Loading course matrix...</p>
        ) : (
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            {/* SVG Quadrant Scatter Plot */}
            <div className="relative rounded-lg border border-slate-100 bg-slate-50 p-4">
              <svg viewBox="0 0 400 260" className="w-full h-64">
                {/* Quadrant lines */}
                <line x1="200" y1="15" x2="200" y2="230" stroke="#cbd5e1" strokeDasharray="4 4" />
                <line x1="35" y1="122" x2="385" y2="122" stroke="#cbd5e1" strokeDasharray="4 4" />
                <rect x="35" y="15" width="350" height="215" fill="none" stroke="#94a3b8" />

                {/* Axis labels */}
                <text x="210" y="250" textAnchor="middle" className="fill-slate-500 text-[10px]">
                  Curriculum Alignment Score (0 → 100)
                </text>
                <text
                  x="14"
                  y="125"
                  textAnchor="middle"
                  transform="rotate(-90 14 125)"
                  className="fill-slate-500 text-[10px]"
                >
                  Demand Velocity (0 → 1.0)
                </text>

                {courses.map((c) => {
                  const cx = 35 + (Math.min(100, Math.max(0, c.alignment_score)) / 100) * 350;
                  const cy = 230 - Math.min(1, Math.max(0, c.demand_velocity)) * 215;
                  const color = (STATUS_COLORS[c.obsolescence_status] || { dot: "#6366f1" }).dot;
                  return (
                    <g
                      key={c.course_code}
                      onMouseEnter={() => setHovered(c)}
                      onMouseLeave={() => setHovered(null)}
                      className="cursor-pointer"
                    >
                      <circle cx={cx} cy={cy} r={8} fill={color} opacity={0.85} stroke="#fff" strokeWidth={2} />
                      <text x={cx} y={cy - 11} textAnchor="middle" className="fill-slate-700 text-[9px] font-semibold">
                        {c.course_code}
                      </text>
                    </g>
                  );
                })}
              </svg>

              {hovered && (
                <div className="mt-2 rounded border border-slate-200 bg-white p-2.5 text-xs shadow-sm">
                  <div className="font-bold text-slate-800">{hovered.title}</div>
                  <div className="text-slate-600">
                    District: {hovered.district_name} • Alignment: {hovered.alignment_score} • Velocity:{" "}
                    {hovered.demand_velocity}
                  </div>
                </div>
              )}
            </div>

            {/* Course Table */}
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500">
                    <th className="py-2 pr-2">Course</th>
                    <th className="py-2 pr-2">District</th>
                    <th className="py-2 pr-2">Score</th>
                    <th className="py-2">Classification</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {courses.map((c) => {
                    const style = STATUS_COLORS[c.obsolescence_status] || { badge: "bg-slate-100 text-slate-700" };
                    return (
                      <tr key={c.course_code}>
                        <td className="py-2.5 pr-2">
                          <div className="font-semibold text-slate-800">{c.course_code}</div>
                          <div className="text-slate-500">{c.title}</div>
                        </td>
                        <td className="py-2.5 pr-2 text-slate-700">{c.district_name}</td>
                        <td className="py-2.5 pr-2 font-bold text-slate-800">{c.alignment_score}</td>
                        <td className="py-2.5">
                          <span className={`rounded-full px-2 py-0.5 font-medium ${style.badge}`}>
                            {c.obsolescence_status}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
