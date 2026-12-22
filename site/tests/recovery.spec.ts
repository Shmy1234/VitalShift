import { expect, test } from "@playwright/test";
import study from "../data/runs/800.json" with { type: "json" };

test("guest recovers the selected ten-seed interval after an invalid question", async ({
  page,
}) => {
  expect(study.seeds).toEqual(Array.from({ length: 10 }, (_, i) => 1234 + i));
  const pair = study.cells.filter(
    (row) => row.train === "routine_dense" && row.test === "routine_sparse",
  );
  const standard = pair.find((row) => row.method === "standard")!.auroc;
  const randomized = pair.find((row) => row.method === "randomized")!.ece;
  expect(standard).toEqual({ mean: 0.5459, low: 0.5292, high: 0.5628 });
  expect(randomized).toEqual({ mean: 0.0286, low: 0.0204, high: 0.0365 });
  await page.goto("/");
  await expect(page.locator(".metrics dd [aria-hidden=true]")).toHaveText([
    "+0.096 (0.057 to 0.141)",
    "+0.037 (0.003 to 0.072)",
    "+0.057 (0.025 to 0.091)",
    "10",
  ]);
  await page.getByText("Open in demo").click();
  await page.waitForURL(/study-matrix\/800/);
  await page.getByRole("button", { name: /B routine dense to C routine sparse/ }).click();
  const evidence = page.locator(".evidence");
  await expect(evidence.locator(".measure")).toHaveText("0.546");
  await expect(evidence.locator("code").first()).toHaveText("0.529 to 0.563");
  await expect(evidence.locator("code").last()).toHaveText("0.037 (0.003 to 0.072)");
  await page.getByRole("combobox", { name: "Training", exact: true }).selectOption("randomized");
  await expect(evidence).toContainText("randomized training");
  await page.getByRole("combobox", { name: "Metric", exact: true }).selectOption("ece");
  await expect(evidence.locator(".measure")).toHaveText("0.029");
  await page.getByText("Ask about this cell").click();
  const main = page.locator("main");
  const question = main.getByLabel("Question", { exact: true });
  await question.fill("   ");
  const response = page.waitForResponse("**/api/ask");
  await page.getByRole("button", { name: "Explain cell" }).click();
  expect((await response).status()).toBe(400);
  await expect(main.locator(".ask [role=status]")).toContainText("enter a question");
  await expect(question).toHaveAttribute("aria-invalid", "true");
  await question.fill("How uncertain is this ECE estimate?");
  await expect(main.locator(".ask [role=status]")).toBeEmpty();
  await expect(question).toHaveAttribute("aria-invalid", "false");
  await main.getByText(/Source · Synthetic/).click();
  await expect(page).toHaveURL(/intervals\/800/);
  await expect(evidence.locator("h2")).toHaveText("B → C · ECE");
  await expect(evidence).toContainText("randomized training");
  await expect(evidence.locator(".measure")).toHaveText("0.029");
  await expect(evidence.locator("code").first()).toHaveText("0.020 to 0.036");
  await expect(evidence.locator("code").last()).toHaveText("0.050 (0.013 to 0.113)");
});
