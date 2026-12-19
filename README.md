# ExpandTesting Notes

Run these commands from the `expandtesting-notes` directory with Node.js 24 and npm.

```sh
npm ci
npx playwright install chromium firefox webkit
npm run typecheck
npm test
```

Use `npm run test:headed` for visible browsers or `npm test -- --project=firefox`
for one browser. Run `npm run report` to open the latest HTML report.
Failed tests retain screenshots and traces in `test-results/`.

The suite targets https://practice.expandtesting.com by default. Set
`NOTES_ORIGIN` to another origin serving the same `/notes/app/` and
`/notes/api/` routes. Each test creates a fresh account on that host.
Registration uses the UI. Login uses the API to prepare its account.
Accounts persist after the run.

## Adding a test

Place specs under `tests/e2e/<feature>/`. Import `test` and `expect` from
`fixtures/test.ts`. Keep locators and actions in `pages/` and assertions in
the spec. Request the `registeredUser` fixture only when the test needs an
existing account.

With `CI=true`, Playwright uses one worker, retries failures once and rejects
focused tests. Run `npm run typecheck` before `npm test` in CI.
