/**
 * The study's Python code inside the page (or a Node test), on Pyodide: the build ships the unchanged modules as one
 * JSON file (py/files.json, with each file's SHA-256), and this writes them into Pyodide's file system and imports the
 * site's small driver, bcb_web.py.
 */

/** py/files.json, as scripts/build.mjs writes it. */
export interface PythonFiles {
  /** Relative path -> file text. */
  files: Record<string, string>
  /** Relative path -> SHA-256 (hex) of the file's bytes. */
  sha256: Record<string, string>
  /** Where each study module came from in the repository, for the record. */
  source: string
}

/** What the site uses of Pyodide's API, in the browser and in Node. */
export interface PyodideLike {
  FS: { mkdirTree(path: string): void; writeFile(path: string, data: string): void }
  runPython(code: string): unknown
  pyimport(name: string): unknown
}

/** A bcb_web.Game (see site/py/bcb_web.py): every call takes and returns JSON text. */
export interface PyGame {
  reset_options(): string
  config_line(): string
  rules(): string
  start(observation: string): void
  ask(): string
  request(slot: number): string
  answer(slot: number, response: string, latencyS: number, retries: number): string
  fail(slot: number, message: string): string
  stop(): void
  actions(): string
  after(step: string): string
  summary(wallSeconds: number): string
  destroy?(): void
}

export interface PythonSide {
  newGame(setup: string): PyGame
  /** Any other module from the shipped files (the identity check imports bcb_check). */
  module(name: string): Record<string, (...args: unknown[]) => unknown>
}

const ROOT = '/bcb'

export function installPython(pyodide: PyodideLike, files: PythonFiles): PythonSide {
  for (const [path, text] of Object.entries(files.files)) {
    const full = `${ROOT}/${path}`
    pyodide.FS.mkdirTree(full.slice(0, full.lastIndexOf('/')))
    pyodide.FS.writeFile(full, text)
  }
  pyodide.runPython(`import sys\nif ${JSON.stringify(ROOT)} not in sys.path:\n    sys.path.insert(0, ${JSON.stringify(ROOT)})`)
  const web = pyodide.pyimport('bcb_web') as { Game: (setup: string) => PyGame }
  return {
    newGame: (setup) => web.Game(setup),
    module: (name) => pyodide.pyimport(name) as Record<string, (...args: unknown[]) => unknown>,
  }
}

/** The last line of a Python traceback ("ValueError: ..."), for an error message. */
export function pythonErrorLine(error: unknown): string {
  const text = error instanceof Error ? error.message : String(error)
  const lines = text.trim().split('\n').filter((line) => line.trim() !== '')
  return lines.at(-1) ?? text
}
