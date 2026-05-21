import { useState, useEffect } from 'react'
import axios from 'axios'
import { Shield, Image, Video, FileText, AlertTriangle, CheckCircle, TrendingUp } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'

const RISK_COLORS = { low: '#10b981', medium: '#f59e0b', high: '#ef4444' }

export default function DashboardPage() {
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get('/api/reports/?limit=50')
      .then(r => setReports(r.data.reports || []))
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const images  = reports.filter(r => r.type === 'image')
  const videos  = reports.filter(r => r.type === 'video')
  const flagged = reports.filter(r => r.result?.flagged || r.combined_flagged)

  const riskDist = Object.entries(
    reports.reduce((acc, r) => {
      const risk = r.result?.risk_level || r.combined_risk_level || 'low'
      acc[risk] = (acc[risk] || 0) + 1
      return acc
    }, {})
  ).map(([name, value]) => ({ name, value }))

  const labelDist = Object.entries(
    reports.reduce((acc, r) => {
      const label = r.result?.label || r.video_moderation?.dominant_label || 'unknown'
      acc[label] = (acc[label] || 0) + 1
      return acc
    }, {})
  ).map(([name, value]) => ({ name, value }))

  const StatCard = ({ icon: Icon, label, value, color = 'text-accent-purple' }) => (
    <div className="glass rounded-xl p-5 flex items-center gap-4">
      <div className={`p-3 rounded-lg bg-dark-600`}>
        <Icon className={`w-6 h-6 ${color}`} />
      </div>
      <div>
        <p className="text-gray-400 text-xs">{label}</p>
        <p className="text-2xl font-bold text-white">{value}</p>
      </div>
    </div>
  )

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-white">Dashboard</h1>
        <p className="text-gray-500 text-sm mt-1">Overview of moderation activity</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard icon={FileText}       label="Total Reports"   value={reports.length} />
        <StatCard icon={Image}          label="Images Analyzed" value={images.length}  color="text-accent-blue" />
        <StatCard icon={Video}          label="Videos Analyzed" value={videos.length}  color="text-accent-cyan" />
        <StatCard icon={AlertTriangle}  label="Flagged Content" value={flagged.length} color="text-accent-red" />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Label distribution */}
        <div className="glass rounded-xl p-5">
          <h2 className="text-sm font-semibold text-gray-300 mb-4">Content Label Distribution</h2>
          {labelDist.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={labelDist}>
                <XAxis dataKey="name" tick={{ fill: '#9ca3af', fontSize: 12 }} />
                <YAxis tick={{ fill: '#9ca3af', fontSize: 12 }} />
                <Tooltip contentStyle={{ background: '#1a1a27', border: '1px solid #2e2e4a', color: '#fff' }} />
                <Bar dataKey="value" fill="#7c3aed" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : <p className="text-gray-600 text-sm text-center py-10">No data yet</p>}
        </div>

        {/* Risk pie */}
        <div className="glass rounded-xl p-5">
          <h2 className="text-sm font-semibold text-gray-300 mb-4">Risk Level Breakdown</h2>
          {riskDist.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie data={riskDist} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}>
                  {riskDist.map(entry => (
                    <Cell key={entry.name} fill={RISK_COLORS[entry.name] || '#6b7280'} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ background: '#1a1a27', border: '1px solid #2e2e4a', color: '#fff' }} />
              </PieChart>
            </ResponsiveContainer>
          ) : <p className="text-gray-600 text-sm text-center py-10">No data yet</p>}
        </div>
      </div>

      {/* Recent reports */}
      <div className="glass rounded-xl p-5">
        <h2 className="text-sm font-semibold text-gray-300 mb-4">Recent Reports</h2>
        {loading ? (
          <p className="text-gray-600 text-sm">Loading…</p>
        ) : reports.length === 0 ? (
          <p className="text-gray-600 text-sm">No reports yet. Start by moderating an image or video.</p>
        ) : (
          <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
            {reports.slice(0, 10).map(r => (
              <div key={r.report_id} className="flex items-center justify-between bg-dark-800 rounded-lg px-4 py-3">
                <div className="flex items-center gap-3">
                  {r.type === 'image' ? <Image className="w-4 h-4 text-accent-blue" /> : <Video className="w-4 h-4 text-accent-cyan" />}
                  <span className="text-sm text-gray-300 truncate max-w-xs">{r.filename}</span>
                </div>
                <div className="flex items-center gap-3">
                  {(r.result?.flagged || r.combined_flagged)
                    ? <AlertTriangle className="w-4 h-4 text-red-400" />
                    : <CheckCircle className="w-4 h-4 text-green-400" />}
                  <span className={`text-xs px-2 py-0.5 rounded-full ${
                    (r.result?.risk_level || r.combined_risk_level) === 'high' ? 'bg-red-900 text-red-300' :
                    (r.result?.risk_level || r.combined_risk_level) === 'medium' ? 'bg-yellow-900 text-yellow-300' :
                    'bg-green-900 text-green-300'
                  }`}>
                    {r.result?.risk_level || r.combined_risk_level || 'low'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
