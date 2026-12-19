import { test as base, expect } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { NotesPage } from '../pages/NotesPage';
import { RegistrationPage } from '../pages/RegistrationPage';
import { createRegistrationData, type RegistrationData } from '../test-data/registration.data';

interface NotesFixtures {
  loginPage: LoginPage;
  notesPage: NotesPage;
  registrationPage: RegistrationPage;
  registeredUser: RegistrationData;
}

export const test = base.extend<NotesFixtures>({
  loginPage: async ({ page }, use) => {
    await use(new LoginPage(page));
  },
  notesPage: async ({ page }, use) => {
    await use(new NotesPage(page));
  },
  registrationPage: async ({ page }, use) => {
    await use(new RegistrationPage(page));
  },
  registeredUser: async ({ request }, use) => {
    const user = createRegistrationData();
    const response = await request.post('api/users/register', { data: user });
    await expect(response).toBeOK();
    await use(user);
  },
});

export { expect };
