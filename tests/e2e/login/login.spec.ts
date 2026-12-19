import { test, expect } from '../../../fixtures/test';

test('LOGIN-01 logs in with a registered email and valid password', async ({
  loginPage,
  notesPage,
  registeredUser,
}) => {
  await loginPage.open();
  await loginPage.login(registeredUser);

  await expect(notesPage.logout).toBeVisible();
  await expect(notesPage.addNewNote).toBeVisible();
});
