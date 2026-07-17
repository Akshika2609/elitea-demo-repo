import { chromium } from "playwright";
import { mkdir, readdir, rename, writeFile } from "fs/promises";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const projectRoot = path.resolve(__dirname, "..");
const testingDir = path.join(projectRoot, "testing");
const url = "http://localhost:5500";

await mkdir(testingDir, { recursive: true });

const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({
  viewport: { width: 1280, height: 720 },
  recordVideo: {
    dir: testingDir,
    size: { width: 1280, height: 720 },
  },
});

const page = await context.newPage();
await page.goto(url, { waitUntil: "networkidle" });

const title = await page.title();
const heading = await page.locator("h1").first().textContent();
const screenshotPath = path.join(testingDir, "verification-screenshot.png");

await page.waitForTimeout(2500);
await page.screenshot({ path: screenshotPath, fullPage: true });

const report = {
  url,
  title,
  heading: heading?.trim(),
  pageLoaded: title === "Agentic IDE is Awesome" && heading?.includes("Agentic IDE is Awesome"),
  timestamp: new Date().toISOString(),
};

await page.close();
await context.close();
await browser.close();

const files = await readdir(testingDir);
const webm = files.find((f) => f.endsWith(".webm"));
if (webm) {
  await rename(path.join(testingDir, webm), path.join(testingDir, "landing-page-demo.webm"));
  report.video = "testing/landing-page-demo.webm";
}

report.screenshot = "testing/verification-screenshot.png";
await writeFile(path.join(testingDir, "verification-report.json"), JSON.stringify(report, null, 2));

console.log(JSON.stringify(report, null, 2));
process.exit(report.pageLoaded ? 0 : 1);
