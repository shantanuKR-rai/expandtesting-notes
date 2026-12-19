import { randomUUID } from 'node:crypto';

export function uniqueEmail() {
  return `qa-${randomUUID()}@example.com`;
}
