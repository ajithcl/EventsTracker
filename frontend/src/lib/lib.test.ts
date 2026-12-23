import { ApiError, buildQuery } from './api'
import { validateImageFile } from './images'
import { formatDate, monthLabel } from './utils'
import { groupByMonth } from '@/features/events/groupByMonth'
import type { EventItem } from './types'

describe('buildQuery', () => {
  it('skips empty values and encodes the rest', () => {
    expect(buildQuery({ a: 'x y', b: '', c: undefined, d: 2 })).toBe('?a=x+y&d=2')
    expect(buildQuery({})).toBe('')
  })
})

describe('ApiError', () => {
  it('uses detail, then the first field message', () => {
    expect(new ApiError(400, { detail: 'Nope' }).message).toBe('Nope')
    const err = new ApiError(400, { name: ['Too long'], comments: ['Bad'] })
    expect(err.message).toBe('Too long')
    expect(err.fieldErrors).toEqual({ name: 'Too long', comments: 'Bad' })
  })
})

describe('validateImageFile', () => {
  it('accepts images and rejects other types and big files', () => {
    expect(validateImageFile(new File(['x'], 'a.PNG'))).toBeNull()
    expect(validateImageFile(new File(['x'], 'a.html'))).toMatch(/only JPG/)
    const big = new File([new Uint8Array(5 * 1024 * 1024 + 1)], 'big.jpg')
    expect(validateImageFile(big)).toMatch(/5 MB/)
  })
})

describe('dates', () => {
  it('formats ISO dates without timezone shifts', () => {
    expect(
      formatDate('2024-03-01', { year: 'numeric', month: 'numeric', day: 'numeric' }),
    ).toContain('2024')
    expect(monthLabel('2024-03-01')).toContain('2024')
  })
})

describe('groupByMonth', () => {
  it('groups consecutive events by month', () => {
    const ev = (date: string) => ({ id: date, date }) as EventItem
    const groups = groupByMonth([ev('2024-03-05'), ev('2024-03-01'), ev('2024-02-10')])
    expect(groups.map((g) => [g.month, g.events.length])).toEqual([
      ['2024-03', 2],
      ['2024-02', 1],
    ])
  })
})
