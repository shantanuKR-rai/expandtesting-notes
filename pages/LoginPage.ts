import type { Page } from '@playwright/test';
import type { Credentials } from '../test-data/registration.data';

export class LoginPage {
  constructor(private readonly page: Page) {}

  async open() {
    await this.page.goto('app/login', { waitUntil: 'domcontentloaded' });
  }

  async login(user: Credentials) {
    await this.page.getByTestId('login-email').fill(user.email);
    await this.page.getByTestId('login-password').fill(user.password);
    await this.page.getByTestId('login-submit').click();
  }
}
