import { AlertTriangle, CheckCircle, Info } from 'lucide-react'
import { RadialBarChart, RadialBar, ResponsiveContainer } from 'recharts'

const RISK_STYLES = {
  high:   { bg: 'bg-red-900 bg-opacity-30',    border: 'border-red-700',    text: 'text-red-400',    label: 'HIGH RISK' },
  medium: { bg: 'bg-yellow-900 bg-opacity-30', border: 'border-yellow-700', text: 'text-yellow-400', label: 'MEDIUM RISK' },
  low:    { bg: 'bg-green-900 bg-opacity-30',  border: 'border-green-700',  text: 'text-green-400',  label: 'SAFE' },
}

export default function ModerationResult({ result, type = 'image' }) {
  if (!result) return null

  if (type === 'image') return <ImageResult result={result} />
  if (type === 'video') return <VideoResult result={result} />
  return null
}

function ConfidenceBar({ label, value, color = '#7c3aed' }) {
  return (
    <div>
      <div className="flex justify-between text-xs text-gray-400 mb-1">
        <span className="capitalize">{label}</span>
        <span>{(value * 100).toFixed(1)}%</span>
      </div>
      <div className="h-1.5 bg-dark-600 rounded-full overflow-hidden">
        <div className="h-full rounded-full transition-all duration-500" style={{ width: `${value * 100}%`, background: color }} />
      </div>
    </div>
  )
}

function RiskBadge({ risk, flagged }) {
  const s = RISK_STYLES[risk] || RISK_STYLES.low
  return (
    <div className={`flex items-center gap-2 px-4 py-2 rounded-lg border ${s.bg} ${s.border}`}>
      {flagged ? <AlertTriangle className={`w-4 h-4 ${s.text}`} /> : <CheckCircle className={`w-4 h-4 ${s.text}`} />}
      <span className={`text-sm font-bold ${s.text}`}>{s.label}</span>
    </div>
  )
}

function ImageResult({ result }) {
  const cls = result.classification || result
  const SCORE_COLORS = { adult: '#ef4444', normal: '#10b981', violent: '#f59e0b' }

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs text-gray-500">Detected Label</p>
          <p className="text-2xl font-bold text-white capitalize">{cls.label}</p>
        </div>
        <RiskBadge risk={cls.risk_level} flagged={cls.flagged} />
      </div>

      <div className="space-y-3">
        <p className="text-xs text-gray-500 font-medium uppercase tracking-wider">Confidence Scores</p>
        {Object.entries(cls.scores || {}).map(([label, val]) => (
          <ConfidenceBar key={label} label={label} value={val} color={SCORE_COLORS[label]} />
        ))}
      </div>

      <div className="glass rounded-lg px-4 py-3 flex items-start gap-2">
        <Info className="w-4 h-4 text-gray-500 mt-0.5 flex-shrink-0" />
        <p className="text-xs text-gray-400">{result.summary}</p>
      </div>
    </div>
  )
}

function VideoResult({ result }) {
  const vm = result.video_moderation || {}
  const aa = result.audio_analysis || {}
  const flaggedTs = vm.flagged_timestamps || []

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs text-gray-500">Overall Verdict</p>
          <p className="text-2xl font-bold text-white capitalize">{vm.dominant_label || 'unknown'}</p>
        </div>
        <RiskBadge risk={result.combined_risk_level} flagged={result.combined_flagged} />
      </div>

      {/* Video stats */}
      <div className="grid grid-cols-3 gap-3">
        {[
          { label: 'Frames Analyzed', val: vm.total_frames_analyzed },
          { label: 'Frames Flagged',  val: vm.flagged_frames_count },
          { label: 'Avg Confidence',  val: `${((vm.average_confidence || 0) * 100).toFixed(1)}%` },
        ].map(s => (
          <div key={s.label} className="bg-dark-800 rounded-lg p-3 text-center">
            <p className="text-lg font-bold text-white">{s.val}</p>
            <p className="text-xs text-gray-500 mt-0.5">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Audio */}
      <div className="glass rounded-lg p-4 space-y-2">
        <p className="text-xs text-gray-500 font-medium uppercase tracking-wider">Audio Analysis</p>
        {aa.transcript ? (
          <p className="text-sm text-gray-300 italic">"{aa.transcript.slice(0, 150)}{aa.transcript.length > 150 ? '…' : ''}"</p>
        ) : (
          <p className="text-xs text-gray-600">No transcript available</p>
        )}
        {aa.harmful_keywords_found?.length > 0 && (
          <div className="flex flex-wrap gap-1 mt-2">
            {aa.harmful_keywords_found.map(kw => (
              <span key={kw} className="text-xs bg-red-900 bg-opacity-40 text-red-400 border border-red-800 rounded px-2 py-0.5">{kw}</span>
            ))}
          </div>
        )}
      </div>

      {/* Flagged timestamps */}
      {flaggedTs.length > 0 && (
        <div className="glass rounded-lg p-4 space-y-2">
          <p className="text-xs text-gray-500 font-medium uppercase tracking-wider">Flagged Timestamps</p>
          <div className="space-y-1 max-h-40 overflow-y-auto pr-1">
            {flaggedTs.map((ts, i) => (
              <div key={i} className="flex items-center justify-between text-sm">
                <span className="font-mono text-accent-cyan">{ts.timestamp_label}</span>
                <span className="capitalize text-gray-400">{ts.label}</span>
                <span className="text-gray-500">{(ts.confidence * 100).toFixed(1)}%</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="glass rounded-lg px-4 py-3 flex items-start gap-2">
        <Info className="w-4 h-4 text-gray-500 mt-0.5 flex-shrink-0" />
        <p className="text-xs text-gray-400">{result.summary}</p>
      </div>
    </div>
  )
}
