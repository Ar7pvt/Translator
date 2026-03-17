import { test, expect } from '@playwright/test'

test('homepage loads successfully', async ({ page }) => {
  await page.goto('/')

  const title = page.locator('h1')
  await expect(title).toContainText('Voice Language Translator')
})

test('displays language selectors', async ({ page }) => {
  await page.goto('/')

  const sourceSelect = page.locator('[aria-label="Source language"]')
  const targetSelect = page.locator('[aria-label="Target language"]')

  await expect(sourceSelect).toBeVisible()
  await expect(targetSelect).toBeVisible()
})
