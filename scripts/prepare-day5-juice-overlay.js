/* Build a temporary test overlay from the committed Juice Shop TypeScript files. */
const fs = require('node:fs')
const path = require('node:path')
const ts = require(process.env.SECURELOOP_TS_MODULE || 'typescript')

const sourceRoot = process.argv[2]
const outputRoot = process.argv[3]
if (!sourceRoot || !outputRoot) {
  throw new Error('Usage: node prepare-day5-juice-overlay.js SOURCE_ROOT OUTPUT_ROOT')
}

for (const relative of ['routes/login.ts', 'routes/search.ts', 'lib/insecurity.ts']) {
  const source = fs.readFileSync(path.join(sourceRoot, relative), 'utf8')
  const result = ts.transpileModule(source, {
    fileName: relative,
    reportDiagnostics: true,
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      target: ts.ScriptTarget.ES2020,
      esModuleInterop: true
    }
  })
  const errors = result.diagnostics?.filter((item) => item.category === ts.DiagnosticCategory.Error) ?? []
  if (errors.length) throw new Error(`${relative}: ${errors.length} transpilation errors`)
  const output = path.join(outputRoot, 'build', relative.replace(/\.ts$/, '.js'))
  fs.mkdirSync(path.dirname(output), { recursive: true })
  fs.writeFileSync(output, result.outputText)
  console.log(`Transpiled ${relative}`)
}
