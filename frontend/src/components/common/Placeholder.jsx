import { construction } from 'lucide-react'

export default function Placeholder({ title }) {
  return (
    <div className="flex h-full flex-col items-center justify-center py-20 text-slate-400">
      <construction size={48} className="mb-4" />
      <h2 className="text-xl font-semibold text-slate-500 dark:text-slate-400">{title}</h2>
      <p className="mt-1 text-sm">This page is coming in a later phase.</p>
    </div>
  )
}
