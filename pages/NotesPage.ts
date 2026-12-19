import type { Locator, Page } from '@playwright/test';

export class NotesPage {
  readonly logout: Locator;
  readonly addNewNote: Locator;

  constructor(page: Page) {
    this.logout = page.getByTestId('logout');
    this.addNewNote = page.getByTestId('add-new-note');
  }
}
