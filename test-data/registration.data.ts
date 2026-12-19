import { randomUUID } from 'node:crypto';
import { uniqueEmail } from '../utils/unique-email';

export interface Credentials {
  email: string;
  password: string;
}

export interface RegistrationData extends Credentials {
  name: string;
}

export function createRegistrationData(): RegistrationData {
  return {
    email: uniqueEmail(),
    name: 'Alex Taylor',
    password: `Qa1!${randomUUID().slice(0, 12)}`,
  };
}
