/**
 * Python in the browser: Pyodide from this site's own copy (pyodide/, copied from the pinned npm package by the
 * build), then the study's modules from py/files.json. Nothing is fetched from anywhere else.
 */
import { installPython, type PythonFiles, type PythonSide } from './python'

let loading: Promise<PythonSide> | null = null

export function loadPythonSide(): Promise<PythonSide> {
  loading ??= (async () => {
    const base = new URL('pyodide/', document.baseURI).href
    const { loadPyodide } = (await import(/* @vite-ignore */ `${base}pyodide.mjs`)) as {
      loadPyodide(options: { indexURL: string }): Promise<unknown>
    }
    const [pyodide, files] = await Promise.all([
      loadPyodide({ indexURL: base }),
      fetch(new URL('py/files.json', document.baseURI), { credentials: 'omit' }).then((r) => {
        if (!r.ok) throw new Error(`could not load the game's Python files (${r.status})`)
        return r.json() as Promise<PythonFiles>
      }),
    ])
    return installPython(pyodide as never, files)
  })()
  loading.catch(() => {
    loading = null // let a later Play try again
  })
  return loading
}
