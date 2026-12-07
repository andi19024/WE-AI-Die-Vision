const { test, expect } = require("@playwright/test");

test.beforeEach(async ({ page }) => {
  await page.goto("/");
});

test("fits a narrow mobile viewport without horizontal scrolling", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 740 });

  const dimensions = await page.evaluate(() => ({
    viewport: document.documentElement.clientWidth,
    content: document.documentElement.scrollWidth,
  }));
  expect(dimensions.content).toBeLessThanOrEqual(dimensions.viewport);
  await expect(page.getByRole("heading", { name: "Gemeinsam entscheiden" })).toBeVisible();
  await expect(page.getByLabel("Was möchtest du verbessern?")).toBeVisible();

  const controls = await page.getByRole("button").evaluateAll((buttons) =>
    buttons.map((button) => {
      const rect = button.getBoundingClientRect();
      return { x: rect.x, right: rect.right, width: rect.width, height: rect.height };
    }),
  );
  for (const control of controls) {
    expect(control.x).toBeGreaterThanOrEqual(0);
    expect(control.right).toBeLessThanOrEqual(dimensions.viewport);
    expect(control.height).toBeGreaterThanOrEqual(44);
  }
});

test("keeps proposals and test votes local and supports clearing them", async ({ page }) => {
  await page.getByLabel("Was möchtest du verbessern?").fill("Mehr offene Bildungsangebote");
  await page.getByRole("button", { name: "Vorschlag lokal hinzufügen" }).click();

  const proposal = page.getByText("Mehr offene Bildungsangebote");
  await expect(proposal).toBeVisible();
  await page.getByRole("button", { name: "Dafür" }).click();
  await expect(page.getByRole("button", { name: "Dafür" })).toHaveAttribute("aria-pressed", "true");

  await page.reload();
  await expect(page.getByText("Mehr offene Bildungsangebote")).toBeVisible();
  await expect(page.getByRole("button", { name: "Dafür" })).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator("#storage-status")).toContainText("nicht übertragen");

  await page.getByRole("button", { name: "Lokale Vorschläge löschen" }).click();
  await expect(page.getByText("Noch keine Vorschläge. Deine Ideen bleiben lokal.")).toBeVisible();
  await expect(page.getByRole("button", { name: "Lokale Vorschläge löschen" })).toBeDisabled();
});

test("explains when browser storage is unavailable and keeps the current tab usable", async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, "localStorage", {
      configurable: true,
      get() {
        throw new DOMException("Storage is disabled", "SecurityError");
      },
    });
  });
  await page.reload();

  await expect(page.locator("#storage-status")).toContainText("Browser-Speicher nicht verfügbar");
  await page.getByLabel("Was möchtest du verbessern?").fill("Test ohne dauerhaften Speicher");
  await page.getByRole("button", { name: "Vorschlag lokal hinzufügen" }).click();
  await expect(page.getByText("Test ohne dauerhaften Speicher")).toBeVisible();
  await expect(page.locator("#storage-status")).toContainText("bis zum Schließen dieses Tabs");
});
