import { freshToken } from './auth'

const BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:5080'

export class ApiError extends Error {
  constructor(status, problem) {
    super(problem?.detail || problem?.title || `HTTP ${status}`)
    this.status = status
    this.problem = problem
  }
}

/** .NET API çağrısı: Bearer token ekler, hata olursa ProblemDetails mesajını fırlatır. */
export async function api(path, { method = 'GET', body, query } = {}) {
  const url = new URL(BASE + path)
  Object.entries(query ?? {}).forEach(([k, v]) => v !== undefined && v !== null && v !== '' && url.searchParams.set(k, v))
  const res = await fetch(url, {
    method,
    headers: {
      Authorization: `Bearer ${await freshToken()}`,
      ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}),
    },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })
  if (res.status === 204) return null
  const isJson = (res.headers.get('content-type') ?? '').includes('json')
  const data = isJson ? await res.json() : await res.text()
  if (!res.ok) throw new ApiError(res.status, isJson ? data : { detail: data })
  return data
}

export const fmtDate = (v) => (v ? new Date(v).toLocaleString('tr-TR', { dateStyle: 'short', timeStyle: 'short' }) : '-')
export const fmtUsd = (v) => (v === undefined || v === null ? '-' : `$${Number(v).toFixed(4)}`)

export const LABELS = {
  Malfunction: 'Arıza', Warranty: 'Garanti', SparePart: 'Yedek parça', Complaint: 'Şikayet', Other: 'Diğer',
  Low: 'Düşük', Normal: 'Normal', High: 'Yüksek', Urgent: 'Acil',
  New: 'Yeni', Classified: 'Sınıflandırıldı', Assigned: 'Atandı', InProgress: 'İşlemde', Resolved: 'Çözüldü', Closed: 'Kapandı',
  Pending: 'Bekliyor', Approved: 'Onaylandı', Rejected: 'Reddedildi', Expired: 'Süresi doldu', NeedsReview: 'İncelenmeli',
  PartOrder: 'Parça siparişi', CustomerReply: 'Müşteri yanıtı',
  CustomerRep: 'Müşteri temsilcisi', FieldTechnician: 'Saha teknisyeni', DealerTechnician: 'Bayi teknisyeni',
  WarrantySpecialist: 'Garanti uzmanı', SshManager: 'SSH yöneticisi', SystemAdmin: 'Sistem yöneticisi',
}
export const label = (v) => LABELS[v] ?? v ?? '-'

/** multipart/form-data gönderimi (ses dosyası yükleme). Content-Type'ı tarayıcı sınırla birlikte koyar. */
export async function apiForm(path, formData) {
  const res = await fetch(BASE + path, {
    method: 'POST',
    headers: { Authorization: `Bearer ${await freshToken()}` },
    body: formData,
  })
  const isJson = (res.headers.get('content-type') ?? '').includes('json')
  const data = isJson ? await res.json() : await res.text()
  if (!res.ok) throw new ApiError(res.status, isJson ? data : { detail: data })
  return data
}
