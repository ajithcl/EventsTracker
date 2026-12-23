import * as RadixDialog from '@radix-ui/react-dialog'
import { ChevronLeft, ChevronRight, X } from 'lucide-react'
import { useEffect } from 'react'
import type { EventImage } from '@/lib/types'

export function Lightbox({
  images,
  index,
  onIndexChange,
  onClose,
}: {
  images: EventImage[]
  index: number | null
  onIndexChange: (i: number) => void
  onClose: () => void
}) {
  const open = index !== null
  useEffect(() => {
    if (index === null) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'ArrowRight') onIndexChange((index + 1) % images.length)
      if (e.key === 'ArrowLeft') onIndexChange((index - 1 + images.length) % images.length)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [index, images.length, onIndexChange])

  if (index === null || !images[index]) return null
  return (
    <RadixDialog.Root open={open} onOpenChange={(o) => !o && onClose()}>
      <RadixDialog.Portal>
        <RadixDialog.Overlay className="fixed inset-0 z-50 bg-black/90" />
        <RadixDialog.Content className="fixed inset-0 z-50 flex items-center justify-center p-4 focus:outline-none">
          <RadixDialog.Title className="sr-only">Photo viewer</RadixDialog.Title>
          <RadixDialog.Description className="sr-only">
            Photo {index + 1} of {images.length}
          </RadixDialog.Description>
          <img
            src={images[index].url}
            alt=""
            className="max-h-full max-w-full rounded-lg object-contain"
          />
          <RadixDialog.Close
            aria-label="Close"
            className="absolute right-4 top-4 flex h-10 w-10 cursor-pointer items-center justify-center rounded-full bg-white/15 text-white hover:bg-white/25"
          >
            <X className="h-5 w-5" />
          </RadixDialog.Close>
          {images.length > 1 && (
            <>
              <button
                aria-label="Previous photo"
                onClick={() => onIndexChange((index - 1 + images.length) % images.length)}
                className="absolute left-4 flex h-11 w-11 cursor-pointer items-center justify-center rounded-full bg-white/15 text-white hover:bg-white/25"
              >
                <ChevronLeft className="h-6 w-6" />
              </button>
              <button
                aria-label="Next photo"
                onClick={() => onIndexChange((index + 1) % images.length)}
                className="absolute right-4 flex h-11 w-11 cursor-pointer items-center justify-center rounded-full bg-white/15 text-white hover:bg-white/25"
              >
                <ChevronRight className="h-6 w-6" />
              </button>
              <span className="absolute bottom-5 rounded-full bg-white/15 px-3 py-1 text-sm text-white">
                {index + 1} / {images.length}
              </span>
            </>
          )}
        </RadixDialog.Content>
      </RadixDialog.Portal>
    </RadixDialog.Root>
  )
}
