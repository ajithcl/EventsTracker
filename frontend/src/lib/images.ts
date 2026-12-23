const MAX_BYTES = 5 * 1024 * 1024
export const IMAGE_ACCEPT = 'image/jpeg,image/png,image/gif,image/webp'

export function validateImageFile(file: File): string | null {
  if (!/\.(jpe?g|png|gif|webp)$/i.test(file.name)) return `${file.name}: only JPG, PNG, GIF or WEBP`
  if (file.size > MAX_BYTES) return `${file.name}: larger than 5 MB`
  return null
}
