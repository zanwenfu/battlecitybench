/**
 * Run logs on a static site: a whole log read at once (a saved game, gzip-compressed, or a game just played in the
 * page), in the viewer's RunLog shape, so the viewer's replay and move log work on it unchanged.
 */
import { RunLog } from '../../env/viewer/replay'

/** A log's text (JSON lines) as a RunLog, as the viewer's RunLog.poll() would have read it. */
export function runLogOf(name: string, text: string): RunLog {
  const log = new RunLog(name)
  for (const line of text.split('\n')) {
    if (line.trim() === '') continue
    addRecord(log, JSON.parse(line))
  }
  return log
}

/** Add one record, as RunLog.read() does. */
export function addRecord(log: RunLog, record: Record<string, unknown> & { type?: string; tick?: unknown }): void {
  if (record.type === 'config') log.config = record as never
  else if (record.type === 'turn') log.turns.push(record as never)
  else if (record.type === 'input') log.inputs.push(record as never)
  else if (record.type === 'step') log.steps.push({ ...(record as never as object), shown: log.turns.length } as never)
  else if (record.type === 'summary') log.summary = record as never
  if (typeof record.tick === 'number') log.knownTick = Math.max(log.knownTick, record.type === 'input' ? record.tick + 1 : record.tick)
}

/**
 * A saved log from this site, unpacked in the browser when it is gzip-compressed. Some hosts unpack .gz files on the way
 * (they send them with Content-Encoding: gzip), so the bytes decide, not the name.
 */
export async function fetchLogText(url: string): Promise<string> {
  const response = await fetch(url, { credentials: 'omit' })
  if (!response.ok) throw new Error(`could not load ${url} (${response.status})`)
  const bytes = new Uint8Array(await response.arrayBuffer())
  if (bytes[0] !== 0x1f || bytes[1] !== 0x8b) return new TextDecoder().decode(bytes)
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  return new Response(stream).text()
}
