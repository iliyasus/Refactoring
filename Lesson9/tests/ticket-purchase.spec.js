const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { test, expect } = require("@playwright/test");

const pageUrl = pathToFileURL(path.resolve(__dirname, "../index.html")).href;

test.beforeEach(async ({ page }) => {
  await page.goto(pageUrl);
});

test("rejects an empty viewer name", async ({ page }) => {
  await page.getByRole("button", { name: "Купить билеты" }).click();

  const receipt = page.locator("#receipt");
  await expect(receipt).toHaveText("Ошибка: Введите имя зрителя.");
  await expect(receipt).toHaveCSS("background-color", "rgb(254, 226, 226)");
  await expect(receipt).toHaveCSS("color", "rgb(153, 27, 27)");
});

for (const count of ["0", "-2"]) {
  test(`rejects ticket count ${count}`, async ({ page }) => {
    await page.locator("#viewer-name").fill("Алия");
    await page.locator("#tickets-count").fill(count);
    await page.getByRole("button", { name: "Купить билеты" }).click();

    const receipt = page.locator("#receipt");
    await expect(receipt).toHaveText("Ошибка: Количество билетов должно быть больше нуля.");
    await expect(receipt).toHaveCSS("background-color", "rgb(254, 226, 226)");
  });
}

test("calculates VIP ticket price correctly", async ({ page }) => {
  await page.locator("#viewer-name").fill("Алия");
  await page.locator("#ticket-type").selectOption("vip");
  await page.getByRole("button", { name: "Купить билеты" }).click();

  const receipt = page.locator("#receipt");
  await expect(receipt).toHaveText("Билеты оформлены на: Алия. К оплате: 3000 тг.");
  await expect(receipt).toHaveCSS("background-color", "rgb(220, 252, 231)");
});

test("keeps the standard ticket price unchanged", async ({ page }) => {
  await page.locator("#viewer-name").fill("Алия");
  await page.getByRole("button", { name: "Купить билеты" }).click();

  await expect(page.locator("#receipt")).toHaveText(
    "Билеты оформлены на: Алия. К оплате: 1500 тг.",
  );
});
