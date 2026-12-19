import { defineConfig } from '@playwright/test';

const notesRoot = new URL('/notes/', process.env.NOTES_ORIGIN || 'https://practice.expandtesting.com');

export default defineConfig({
  testDir: './tests/e2e',
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 1 : 2,
  reporter: [
    ['list'],
    ['html', { open: 'never' }],
  ],
  expect: { timeout: 15000 },
  use: {
    baseURL: notesRoot.href,
    screenshot: 'only-on-failure',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
    { name: 'firefox', use: { browserName: 'firefox' } },
    { name: 'webkit', use: { browserName: 'webkit' } },
  ],
});
