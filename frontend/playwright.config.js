import { randomBytes } from 'node:crypto'
import { fileURLToPath } from 'node:url'
import { defineConfig } from '@playwright/test'

const backendDirectory = fileURLToPath(new URL('../backend/', import.meta.url))
const python = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python'
function localPort(name, fallback) {
  const port = Number(process.env[name] ?? fallback)
  if (!Number.isInteger(port) || port < 1024 || port > 65535) throw new Error(`Puerto inválido en ${name}`)
  return port
}
const backendPort = localPort('E2E_API_PORT', 18081)
const frontendPort = localPort('E2E_FRONTEND_PORT', 15173)
const apiURL = `http://127.0.0.1:${backendPort}`
const frontendURL = `http://127.0.0.1:${frontendPort}`
const frontendBuild = `../build/plusbar-e2e/site-${frontendPort}`
process.env.E2E_CONTROL_KEY ||= randomBytes(32).toString('hex')

const viewports = {
  desktop: { width: 1440, height: 900 },
  tablet: { width: 820, height: 1180 },
  mobile: { width: 390, height: 844 },
}

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  workers: 2,
  retries: 0,
  forbidOnly: Boolean(process.env.CI),
  timeout: 45000,
  expect: { timeout: 8000 },
  outputDir: '../build/playwright-results',
  reporter: [
    ['list'],
    ['html', { outputFolder: '../build/playwright-report', open: 'never' }],
    ['json', { outputFile: '../build/playwright-results.json' }],
  ],
  use: {
    baseURL: frontendURL,
    locale: 'es-AR',
    timezoneId: 'America/Argentina/Buenos_Aires',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    trace: 'retain-on-failure',
  },
  projects: ['chromium', 'firefox', 'webkit'].flatMap((browserName) =>
    Object.entries(viewports).map(([size, viewport]) => ({
      name: `${browserName}-${size}`,
      use: { browserName, viewport, hasTouch: size !== 'desktop' },
    })),
  ),
  webServer: [
    {
      command: `"${python}" e2e_server.py`,
      cwd: backendDirectory,
      url: `${apiURL}/api/v1/health`,
      env: { E2E_API_PORT: String(backendPort), E2E_FRONTEND_PORT: String(frontendPort), E2E_CONTROL_KEY: process.env.E2E_CONTROL_KEY },
      reuseExistingServer: false,
      timeout: 90000,
    },
    {
      command: `pnpm exec vite build --outDir ${frontendBuild} && pnpm exec vite preview --outDir ${frontendBuild} --host 127.0.0.1 --port ${frontendPort} --strictPort --bypass-lock`,
      url: frontendURL,
      env: { VITE_API_URL: apiURL },
      reuseExistingServer: false,
    },
  ],
})
