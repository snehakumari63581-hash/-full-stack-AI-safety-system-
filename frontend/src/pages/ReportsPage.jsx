import { useState, useEffect } from 'react'
import axios from 'axios'
import { FileText, Image, Video, AlertTriangle, CheckCircle, ChevronDown, ChevronUp } from 'lucide-react'

function ReportCard({ report }) {
  const [open, setOpen] = useState(false)
  const flagged = report.result?.flagged || report.combined_flagged
  const risk = report.result?.risk_level || report.combined_risk_level || 'low'

  const riskColor = risk === 'high' ? 'text-red-400' : risk === 'medium' ? 'text-yellow-400' : 'text-green-400'
  const riskBg = risk === 'high' ? 'bg-red-900 bg-opacity-20 border-red-800' : risk === 'medium' ? 'bg-yellow-900 bg-opacity-20 border-yellow-800' : 'bg-green-900 bg-opacity-20 border-green-800'

  return (
    <div className={`border rounded-xl overflow-hidden transition-all ${riskBg}`}>
      <button onClick={() => setOpen(!open)} className="w-full flex items-center justify-between px-5 py-4 text-left">
        <div className="flex items-center gap-3">
          {report.type === 'image'
            ? <Image className="w-4 h-4 text-accent-blue flex-shrink-0" />
            : <Video className="w-4 h-4 text-accent-cyan flex-shrink-0" />}
          <div>
            <p className="text-sm font-medium text-white truncate max-w-xs">{report.filename}</p>
            <p className="text-xs text-gray-500">{new Date(report.timestamp).toLocaleString()}</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <span className={`text-xs font-bold uppercase ${riskColor}`}>{risk}</span>
          {flagged ? <AlertTriangle className="w-4 h-4 text-red-400" /> : <CheckCircle className="w-4 h-4 text-green-400" />}
          {open ? <ChevronUp className="w-4 h-4 text-gray-500" /> : <ChevronDown className="w-4 h-4 text-gray-500" />}
        </div>
      </button>

      {open && (
        <div className="px-5 pb-5 border-t border-white border-opacity-10">
          <p className="text-xs text-gray-400 mt-3 mb-3 font-mono">{report.summary}</p>
          <pre className="text-xs text-gray-500 bg-dark-900 rounded-lg p-3 overflow-x-auto max-h-64">
            {JSON.stringify(report.result || { video: report.video_moderation, audio: report.audio_analysis }, null, 2)}
          </pre>
          <p className="text-xs text-gray-600 mt-2">Report ID: {report.report_id}</p>
        </div>
      )}
    </div>
  )
}

export default function ReportsPage() {
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    axios.get('/api/reports/?limit=50')
      .then(r => setReports(r.data.reports || []))
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const filtered = reports.filter(r => {
    if (filter === 'image') return r.type === 'image'
    if (filter === 'video') return r.type === 'video'
    if (filter === 'flagged') return r.result?.flagged || r.combined_flagged
    return true
  })

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Moderation Reports</h1>
        <p className="text-gray-500 text-sm mt-1">All saved moderation reports</p>
      </div>

      {/* Filters */}
      <div className="flex gap-2 flex-wrap">
        {['all', 'image', 'video', 'flagged'].map(f => (
          <button key={f} onClick={() => setFilter(f)}
            className={`px-4 py-1.5 rounded-full text-sm font-medium transition-all ${
              filter === f ? 'bg-accent-purple text-white' : 'bg-dark-700 text-gray-400 hover:text-white'
            }`}>
            {f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
        <span className="ml-auto text-xs text-gray-500 self-center">{filtered.length} reports</span>
      </div>

      {loading ? (
        <p className="text-gray-500 text-sm">Loading reports…</p>
      ) : filtered.length === 0 ? (
        <div className="glass rounded-xl p-10 text-center">
          <FileText className="w-10 h-10 text-gray-700 mx-auto mb-3" />
          <p className="text-gray-500">No reports found</p>
        </div>
      ) : (
        <div className="space-y-3">
          {filtered.map(r => <ReportCard key={r.report_id} report={r} />)}
        </div>
      )}
    </div>
  )
}
