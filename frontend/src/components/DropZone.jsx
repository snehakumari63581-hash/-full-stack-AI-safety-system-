import { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, Film, Image as ImageIcon } from 'lucide-react'
import clsx from 'clsx'

export default function DropZone({ onFile, accept, label, icon: Icon = Upload, disabled = false }) {
  const onDrop = useCallback(files => {
    if (files[0]) onFile(files[0])
  }, [onFile])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, accept, maxFiles: 1, disabled
  })

  return (
    <div
      {...getRootProps()}
      className={clsx(
        'border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all',
        isDragActive
          ? 'border-accent-purple bg-accent-purple bg-opacity-10'
          : 'border-dark-500 hover:border-accent-purple hover:bg-dark-700',
        disabled && 'opacity-50 cursor-not-allowed'
      )}
    >
      <input {...getInputProps()} />
      <Icon className="w-10 h-10 mx-auto mb-3 text-gray-600" />
      <p className="text-sm text-gray-400">
        {isDragActive ? 'Drop to analyze…' : label || 'Drag & drop or click to upload'}
      </p>
    </div>
  )
}
