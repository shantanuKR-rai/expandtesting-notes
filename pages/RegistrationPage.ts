import type { Page } from '@playwright/test';
import type { RegistrationData } from '../test-data/registration.data';

export class RegistrationPage {
  constructor(private readonly page: Page) {}

  async open() {
    await this.page.goto('app/register', { waitUntil: 'domcontentloaded' });
  }

  get successMessage() {
    return this.page.getByText('User account created successfully');
  }

  async register(user: RegistrationData) {
    await this.page.getByLabel('Email address').fill(user.email);
    await this.page.getByLabel('Name', { exact: true }).fill(user.name);
    await this.page.getByTestId('register-password').fill(user.password);
    await this.page.getByTestId('register-confirm-password').fill(user.password);
    await this.page.getByRole('button', { name: 'Register', exact: true }).click();
  }
}
