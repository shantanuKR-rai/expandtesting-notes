import { test, expect } from '../../../fixtures/test';
import { createRegistrationData } from '../../../test-data/registration.data';

test('REG-01 registers a new user with valid details', async ({ registrationPage }) => {
  await registrationPage.open();
  await registrationPage.register(createRegistrationData());

  await expect(registrationPage.successMessage).toBeVisible();
});
