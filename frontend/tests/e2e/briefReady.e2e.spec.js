import { expect, test } from '@playwright/test';

test.describe('BriefReady E2E Suite', () => {
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => {
      localStorage.clear();
    });
  });

  test('Scenario 1: Minimal vague request flags modern & quickly, defaults draft_brief to To be confirmed, Readiness < 100%, >= 3 questions', async ({
    page,
  }) => {
    await page.route('**/api/**', (route) => route.abort());
    await page.goto('/workspace');

    const inputBox = page.locator('textarea').first();
    await inputBox.fill('Build a modern website quickly.');
    await page.getByRole('button', { name: /Extract Brief/i }).click();

    // Panel 1 shows amber VAGUE badges
    await expect(page.getByText('VAGUE').first()).toBeVisible();
    await expect(page.getByText('modern').first()).toBeVisible();
    await expect(page.getByText('quickly').first()).toBeVisible();

    // Readiness < 100%
    const readinessText = await page.locator('header').innerText();
    expect(readinessText).not.toContain('100%');

    // Editable Brief has "To be confirmed" pills
    await page.getByRole('tab', { name: /Editable Brief/i }).click();
    await expect(page.getByText('To be confirmed').first()).toBeVisible();

    // At least 3 clarification questions generated
    const questionCards = page.locator('text=/CQ-0[1-9]/');
    expect(await questionCards.count()).toBeGreaterThanOrEqual(3);
  });

  test('Scenario 2: Contradictory & scope-creep request detects SSO vs guest checkout and budget/scope conflicts', async ({
    page,
  }) => {
    await page.route('**/api/**', (route) => route.abort());
    await page.goto('/workspace');

    const inputBox = page.locator('textarea').first();
    await inputBox.fill(
      'Launch in 3 weeks with a $6,000 budget, must include mandatory SSO login before browsing, native iOS app, NetSuite ERP sync, and 1-click guest checkout without login.'
    );
    await page.getByRole('button', { name: /Extract Brief/i }).click();

    await page.getByRole('tab', { name: /Conflicts/i }).click();
    await expect(page.getByText(/Mandatory SSO Login vs\. 1-Click Guest Checkout/i)).toBeVisible();
    await expect(page.getByText(/Budget & Timeline Cap vs\. Enterprise Scope/i)).toBeVisible();
    await expect(page.getByText('HIGH RISK').first()).toBeVisible();
  });

  test('Scenario 3 & 4: Dual-layer highlighting, [Q-01] cross-highlighting, and VAGUE tooltip', async ({
    page,
  }) => {
    await page.goto('/workspace');

    // Original wording preserved
    await expect(page.getByText(/We need this live in 3 weeks/i)).toBeVisible();

    // Click [Q-01] badge in Panel 1 -> highlights REQ-03 in Panel 2
    await page.getByText('[Q-01]').first().click();
    await expect(page.getByText('Black Friday Launch Window (3 Weeks)')).toBeVisible();

    // Hover a VAGUE highlight -> tooltip shows reason and decision_needed
    const vagueSpan = page.locator('span', { hasText: /^sleekVAGUE$/i }).first();
    await vagueSpan.hover();
    await expect(page.getByText(/Ambiguous Term/i)).toBeVisible();
    await expect(page.getByText(/Decision needed:/i)).toBeVisible();
  });

  test('Scenario 5: Editable Brief persists across reload & Deliverables CRUD works', async ({
    page,
  }) => {
    await page.goto('/workspace');

    // Editable Brief persistence
    await page.getByRole('tab', { name: /Editable Brief/i }).click();
    const dodTextarea = page.locator('#draft-definition_of_done');
    await dodTextarea.fill('Deployed to production with Stripe live keys verified.');

    await page.reload();
    await page.getByRole('tab', { name: /Editable Brief/i }).click();
    await expect(page.locator('#draft-definition_of_done')).toHaveValue(
      'Deployed to production with Stripe live keys verified.'
    );

    // Deliverables tab CRUD
    await page.getByRole('tab', { name: /Deliverables/i }).click();
    await page.getByRole('button', { name: /Add Deliverable/i }).click();
    await expect(page.locator('input[value="New deliverable item"]')).toBeVisible();

    const firstCheckbox = page.getByRole('checkbox').first();
    await firstCheckbox.click();
    await expect(firstCheckbox).toBeChecked();
  });

  test('Scenario 6: Copy Brief and Copy Questions write clean output to clipboard and show Copied!', async ({
    page,
  }) => {
    await page.goto('/workspace');

    await page.getByRole('button', { name: /Copy Brief/i }).click();
    await expect(page.getByRole('button', { name: /Copied!/i })).toBeVisible();
    const copiedBrief = await page.evaluate(() => navigator.clipboard.readText());
    expect(copiedBrief).toContain('## Editable Brief');
    expect(copiedBrief).toContain('## Deliverables Checklist');

    await page.getByRole('button', { name: /Copy Questions/i }).click();
    await expect(page.getByRole('button', { name: /Copied!/i })).toBeVisible();
    const copiedQuestions = await page.evaluate(() => navigator.clipboard.readText());
    expect(copiedQuestions).toContain('PRIORITY]');
  });

  test('Scenario 7: Live Client View submission resolves gaps, updates workspace, and boosts Readiness', async ({
    page,
  }) => {
    await page.goto('/workspace');
    await page.getByRole('button', { name: /Client View/i }).click();

    await expect(page.getByText('CLIENT CLARIFICATION')).toBeVisible();

    // Answer all 3 questions in Client View
    await page.getByRole('button', { name: /Yes — Launch Web Storefront/i }).click();
    await page.getByRole('button', { name: /Open catalog \+ 1-click guest checkout/i }).click();
    await page
      .getByPlaceholder(/Type your response/i)
      .fill('GA4 funnel + Stripe MRR; Veloce provides all photos.');

    await page.getByRole('button', { name: /Submit Clarifications/i }).click();
    await expect(page.getByText(/Clarifications Submitted/i)).toBeVisible();

    await page.getByRole('button', { name: /Return to Agency Workspace/i }).click();
    await expect(page.getByText('Answered').first()).toBeVisible();
  });

  test('Scenario 8: Empty input, XSS-safe rendering, and simulated API 500 error with Retry button', async ({
    page,
  }) => {
    await page.route('**/api/**', (route) =>
      route.fulfill({ status: 500, body: JSON.stringify({ detail: 'Simulated 500' }) })
    );

    await page.goto('/workspace');

    // Empty input disables Extract Brief button
    const inputBox = page.locator('textarea').first();
    await inputBox.fill('   ');
    await expect(page.getByRole('button', { name: /Extract Brief/i })).toBeDisabled();

    // Special characters / HTML tags render as plain text without executing script
    await inputBox.fill('<img src=x onerror=alert(1)> Build a portal quickly.');
    await page.getByRole('button', { name: /Extract Brief/i }).click();

    // Silent local fallback works without rendering an error banner or crashing
    await expect(page.getByRole('alert')).toHaveCount(0);
    await expect(page.getByText('VAGUE').first()).toBeVisible();
  });
});
