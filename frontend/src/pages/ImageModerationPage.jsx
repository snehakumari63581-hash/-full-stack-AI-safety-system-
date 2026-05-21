import { useState } from 'react'
import axios from 'axios'
import { Image as ImageIcon, Loader2, RotateCcw } from 'lucide-react'
import DropZone from '../components/DropZone'
import ModerationResult from '../components/ModerationResult'

export default function ImageModerationPage() {
  const [file, setFile]       = useState(null)
  const [preview, setPreview] = useState(null)
  const [result, setResult]   = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]     = useState('')
  const [progress, setProgress] = useState(0)

  const handleFile = (f) => {
    setFile(f)
    setPreview(URL.createObjectURL(f))
    setResult(null)
    setError('')
  }

  const reset = () => {
    setFile(null); setPreview(null); setResult(null); setError(''); setProgress(0)
  }

  const analyze = async () => {
    if (!file) return
    setLoading(true); setError(''); setProgress(0)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const { data } = await axios.post('/api/moderate/image', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: e => setProgress(Math.round((e.loaded / e.total) * 60)),
      })
      setProgress(100)
      setResult(data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Image Moderation</h1>
          <p className="text-gray-500 text-sm mt-1">Upload an image to detect NSFW, violence, and sensitive content</p>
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
          accept={{ 'image/*': ['.jpg', '.jpeg', '.png', '.webp', '.gif'] }}
          label="Drag & drop an image (JPG, PNG, WebP, GIF)"
          icon={ImageIcon}
          disabled={loading}
        />
      )}

      {/* Preview */}
      {preview && !result && (
        <div className="glass rounded-xl p-4 flex items-start gap-4">
          <img src={preview} alt="preview" className="w-32 h-32 object-cover rounded-lg flex-shrink-0" />
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-white truncate">{file.name}</p>
            <p className="text-xs text-gray-500 mt-1">{(file.size / 1024).toFixed(1)} KB</p>
            {loading && (
              <div className="mt-3">
                <div className="flex items-center justify-between text-xs text-gray-400 mb-1">
                  <span>Analyzing…</span><span>{progress}%</span>
                </div>
                <div className="h-1.5 bg-dark-600 rounded-full">
                  <div className="h-full bg-accent-purple rounded-full transition-all duration-300" style={{ width: `${progress}%` }} />
                </div>
              </div>
            )}
          </div>
          {!loading && (
            <button onClick={analyze} className="bg-accent-purple hover:bg-purple-600 text-white text-sm font-medium px-5 py-2 rounded-lg transition-all glow-purple flex-shrink-0">
              Analyze
            </button>
          )}
          {loading && <Loader2 className="w-5 h-5 text-accent-purple animate-spin flex-shrink-0 mt-1" />}
        </div>
      )}

      {error && (
        <div className="bg-red-900 bg-opacity-20 border border-red-800 rounded-xl p-4 text-red-400 text-sm">{error}</div>
      )}

      {/* Result */}
      {result && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          <div className="glass rounded-xl p-4">
            <img src={preview} alt="analyzed" className="w-full h-56 object-cover rounded-lg" />
            <p className="text-xs text-gray-500 mt-2 truncate">{file.name}</p>
          </div>
          <div className="glass rounded-xl p-5">
            <ModerationResult result={result} type="image" />
          </div>
        </div>
      )}
    </div>
  )
}
