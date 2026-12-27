import { chromium } from "playwright-core";
import assert from "node:assert/strict";
import { STLLoader } from "three/addons/loaders/STLLoader.js";
import { readFileSync } from "node:fs";
const catalog = JSON.parse(readFileSync("dist/catalogue.json"));
const meshes = new Set(
  Object.values(catalog.files).filter((p) => p.endsWith(".stl")),
);
for (const file of meshes) {
  const g = new STLLoader().parse(
    new Uint8Array(readFileSync("dist/" + file)).buffer,
  );
  g.computeBoundingSphere();
  assert.ok(g.boundingSphere.radius > 0, file);
  g.dispose();
}
console.log(meshes.size, "meshes parsed");
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM || "/usr/bin/chromium",
  args: ["--enable-unsafe-swiftshader", "--no-sandbox"],
});
try {
  const page = await browser.newPage({
    viewport: { width: 1380, height: 910 },
  });
  const errors = [];
  page.on("pageerror", (e) => {
    errors.push(e.message);
    console.error(e);
  });
  page.on("response", (r) => {
    if (r.status() >= 400) errors.push(r.url());
  });
  page.setDefaultTimeout(15000);
  await page.goto(process.env.URL || "http://localhost:4181/");
  const ready = () =>
    page.waitForFunction(
      () => document.querySelector("#hint")?.textContent === "Drive",
    );
  await ready();
  if (process.env.SHOTS)
    await page.screenshot({ path: process.env.SHOTS + "/desktop.png" });
  await page.selectOption("#channel", "3");
  await page.locator("#time").evaluate((el) => {
    el.value = 7;
    el.dispatchEvent(new Event("input"));
  });
  assert.equal(await page.locator("output").innerText(), "8.0 mm");
  await page.check("#frame");
  await page.check("#explode");
  await page.selectOption("#focus", "Cone");
  await page.selectOption("#models", { index: 1 });
  await page.waitForSelector(".download");
  await page.waitForFunction(() =>
    document.querySelector("#hint")?.textContent.includes("×"),
  );
  await page.click('a[href="#Experiments"]');
  await page.fill("input[type=search]", "E-301");
  await page.click('.entry[href="#E-301"]');
  await page.waitForFunction(
    () => document.querySelector("#hint")?.textContent === "Single drive",
  );
  await page.click("text=Notes");
  await page.waitForSelector("article h1");
  await page.click('nav a[href="#Parts"]');
  assert.equal(
    await page.locator(".card").count(),
    Object.keys(catalog.files).filter((p) => p.endsWith(".stl")).length,
  );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.click(".brand");
  await ready();
  if (process.env.SHOTS)
    await page.screenshot({ path: process.env.SHOTS + "/phone.png" });
  assert(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  assert.deepEqual(errors, []);
  console.log("Browser checks passed");
} finally {
  await browser.close();
}
