import { test, expect, Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import sharp from "sharp";
import { mkdirSync } from "node:fs";
import { randomUUID } from "node:crypto";
async function audit(page: Page) {
  await page.evaluate(() => document.fonts.ready);
  const results = await new AxeBuilder({ page }).analyze();
  expect
    .soft(
      results.violations
        .filter((x) => ["serious", "critical"].includes(x.impact ?? ""))
        .map((x) => [x.id, x.nodes.map((n) => n.target)]),
      page.url(),
    )
    .toEqual([]);
  expect
    .soft(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), page.url())
    .toBe(true);
}
test("capture real synthetic cells", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 950 });
  await page.goto("/");
  await page.getByText("Try the demo").click();
  await page.waitForURL("**/app");
  for (const [i, search] of ["train=1&test=2", "train=0&test=1", "train=2&test=0"].entries()) {
    await page.goto("/app/study-matrix/800?" + search);
    const matrix = page.getByTestId("matrix");
    await expect(matrix).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    const shot = await matrix.screenshot();
    await sharp(shot)
      .resize(540, 345, { fit: "contain", background: "#f3f7f8" })
      .png()
      .toFile("public/brand/case-" + i + ".png");
  }
  await page.goto("/");
  await page.locator(".hero").screenshot({ path: "test-results/hero.png" });
  await sharp("test-results/hero.png").resize(1200, 630).png().toFile("public/brand/preview.png");
});
test("public routes, account and library ownership", async ({ page }) => {
  for (const path of ["/", "/ai", "/terms", "/privacy", "/sign-in", "/sign-up"]) {
    await page.goto(path);
    await audit(page);
  }
  const email = randomUUID() + "@example.com";
  const password = randomUUID();
  await page.getByLabel("Name", { exact: true }).fill("Study reader");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Create account" }).click();
  await page.waitForURL("**/app");
  await expect(page.getByText("3 saved synthetic runs", { exact: false })).toBeVisible();
  await page.getByRole("link", { name: "Library" }).first().click();
  await page.getByLabel("Folder name").fill("Comparisons");
  await page.getByRole("button", { name: "New folder" }).click();
  await page.getByText("Comparisons", { exact: true }).waitFor();
  await page.getByText("Getting started").click();
  await page.getByText("List view").click();
  await page
    .getByRole("button", { name: /Star Synthetic/ })
    .first()
    .click();
  await expect(page.locator('button[aria-label^="Star"][aria-pressed=true]')).toHaveCount(1);
  await page.getByText("Organize").first().click();
  await page.getByLabel("New name").fill("My synthetic study");
  await page.getByText("Rename", { exact: true }).click();
  await page.getByText("My synthetic study", { exact: true }).waitFor();
  await page.getByLabel("Move to").selectOption({ label: "Comparisons" });
  await expect(page.getByText("My synthetic study", { exact: true })).toHaveCount(0);
  await page.getByRole("link", { name: "Library" }).first().click();
  await page.getByText("Comparisons", { exact: true }).click();
  await page.getByText("My synthetic study", { exact: true }).waitFor();
  const ownerFolderUrl = page.url();
  await page.getByText("Sign out").click();
  await page.waitForURL("http://localhost:3287/");
  const otherEmail = randomUUID() + "@example.com";
  await page.goto("/sign-up");
  await page.getByLabel("Name", { exact: true }).fill("Second reader");
  await page.getByLabel("Email").fill(otherEmail);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Create account" }).click();
  await page.waitForURL("**/app");
  await page.getByRole("link", { name: "Library" }).first().click();
  await expect(page.getByText("Comparisons", { exact: true })).toHaveCount(0);
  await page.goto(ownerFolderUrl);
  await expect(page.getByRole("heading", { name: "404" })).toBeVisible();
  await expect(page.getByText("My synthetic study", { exact: true })).toHaveCount(0);
  await page.goto("/app");
  await page.getByText("Sign out").click();
  await page.waitForURL("http://localhost:3287/");
  await page.goto("/sign-in");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.waitForURL("**/app");
  await page.goto(ownerFolderUrl);
  await expect(page.getByText("My synthetic study", { exact: true })).toBeVisible();
});
test("guest routes, citations, quota, accessibility and themes", async ({ page }) => {
  mkdirSync("docs/screenshots", { recursive: true });
  await page.goto("/");
  await page.getByLabel("Next example").click();
  await page.getByText("Open in demo").click();
  await page.waitForURL(/study-matrix.*train=0/);
  await page.getByRole("combobox", { name: "Metric", exact: true }).first().selectOption("ece");
  await expect(page.locator(".evidence h2")).toContainText("ECE");
  await page.keyboard.press("Control+j");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await page.keyboard.press("Control+k");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  for (const route of [
    "",
    "/library",
    "/study-matrix",
    "/explore-trajectories",
    "/intervals",
    "/methods",
    "/settings",
    "/ask",
  ]) {
    await page.goto("/app" + route);
    await expect(page.locator("main h1")).toBeVisible();
    await audit(page);
    if (route === "/library") {
      await expect(page.getByRole("button", { name: "New folder" })).toHaveCount(0);
      await page.getByText("Getting started").click();
      await expect(page.getByText("Duplicate to my workspace")).toHaveCount(3);
      await expect(page.getByText("Organize", { exact: true })).toHaveCount(0);
      await audit(page);
    }
  }
  for (let i = 0; i < 3; i++) {
    await page.getByRole("button", { name: "Explain cell" }).click();
    await expect(page.locator("main [role=status]")).toContainText(
      i === 2 ? "Daily limit" : "bootstrap interval",
    );
  }
  await page.getByText(/Source · Synthetic/).click();
  await expect(page.locator("main h1")).toHaveText("Intervals");
  for (const theme of ["light", "dark"] as const)
    for (const [device, width, height] of [
      ["desktop", 1440, 960],
      ["phone", 390, 844],
    ] as const) {
      await page.emulateMedia({ colorScheme: theme });
      await page.setViewportSize({ width, height });
      for (const [name, url] of [
        ["home", "/"],
        ["matrix", "/app/study-matrix/800"],
      ]) {
        await page.goto(url);
        await page.waitForLoadState("networkidle");
        await audit(page);
        await page.screenshot({
          path: "docs/screenshots/" + name + "-" + device + "-" + theme + ".png",
          fullPage: true,
        });
      }
    }
});
