import { useState } from 'react'
import axios from 'axios'
import { Video as VideoIcon, Loader2, RotateCcw } from 'lucide-react'
import DropZone from '../components/DropZone'
import ModerationResult from '../components/ModerationResult'

const STEPS = ['Uploading', 'Extracting frames', 'Analyzing frames', 'Transcribing audio', 'Generating report']

export default function VideoModerationPage() {
  const [file, setFile]       = useState(null)
  const [videoUrl, setVideoUrl] = useState(null)
  const [result, setResult]   = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]     = useState('')
  const [step, setStep]       = useState(0)
  const [progress, setProgress] = useState(0)

  const handleFile = (f) => {
    setFile(f)
    setVideoUrl(URL.createObjectURL(f))
    setResult(null); setError(''); setStep(0); setProgress(0)
  }

  const reset = () => {
    setFile(null); setVideoUrl(null); setResult(null); setError(''); setStep(0); setProgress(0)
  }

  const analyze = async () => {
    if (!file) return
    setLoading(true); setError(''); setStep(0); setProgress(0)

    const formData = new FormData()
    formData.append('file', file)

    // Simulate step progression while uploading
    const stepInterval = setInterval(() => {
      setStep(s => Math.min(s + 1, STEPS.length - 1))
    }, 3000)

    try {
      const { data } = await axios.post('/api/moderate/video', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: e => setProgress(Math.round((e.loaded / e.total) * 40)),
        timeout: 300_000, // 5 minutes for large videos
      })
      clearInterval(stepInterval)
      setStep(STEPS.length - 1)
      setProgress(100)
      setResult(data)
    } catch (err) {
      clearInterval(stepInterval)
      setError(err.response?.data?.detail || 'Video analysis failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Video Moderation</h1>
          <p className="text-gray-500 text-sm mt-1">Frame-by-frame analysis + audio transcription & harmful keyword detection</p>
        </div>
        {result && (
          <button onClick={reset} className="flex items-center gap-2 text-sm text-gray-400 hover:text-white transition-colors">
            <RotateCcw className="w-4 h-4" /> New Analysis
          </button>
        )}
      </div>

      {!result && (
        <DropZone
          onFile={handleFile}
          accept={{ 'video/*': ['.mp4', '.mov', '.avi', '.mkv', '.webm'] }}
          label="Drag & drop a video (MP4, MOV, AVI, WebM)"
          icon={VideoIcon}
          disabled={loading}
        />
      )}

      {/* Video preview + controls */}
      {videoUrl && !result && (
        <div className="glass rounded-xl p-4 space-y-4">
          <video src={videoUrl} controls className="w-full rounded-lg max-h-64 object-contain bg-black" />
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-white truncate max-w-xs">{file.name}</p>
              <p className="text-xs text-gray-500">{(file.size / (1024 * 1024)).toFixed(2)} MB</p>
            </div>
            {!loading ? (
              <button onClick={analyze} className="bg-accent-purple hover:bg-purple-600 text-white text-sm font-medium px-5 py-2 rounded-lg transition-all glow-purple">
                Start Analysis
              </button>
            ) : (
              <Loader2 className="w-5 h-5 text-accent-purple animate-spin" />
            )}
          </div>

          {/* Progress steps */}
          {loading && (
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs text-gray-400">
                <span>{STEPS[step]}</span><span>{progress}%</span>
              </div>
              <div className="h-1.5 bg-dark-600 rounded-full">
                <div className="h-full bg-accent-purple rounded-full transition-all duration-500" style={{ width: `${progress}%` }} />
              </div>
              <div className="flex gap-2 flex-wrap mt-2">
                {STEPS.map((s, i) => (
                  <span key={s} className={`text-xs px-2 py-0.5 rounded-full ${
                    i < step ? 'bg-green-900 text-green-400' :
                    i === step ? 'bg-accent-purple bg-opacity-40 text-purple-300' :
                    'bg-dark-600 text-gray-600'
                  }`}>{s}</span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {error && (
        <div className="bg-red-900 bg-opacity-20 border border-red-800 rounded-xl p-4 text-red-400 text-sm">{error}</div>
      )}

      {/* Result */}
      {result && (
        <div className="glass rounded-xl p-5">
          <ModerationResult result={result} type="video" />
        </div>
      )}
    </div>
  )
}
