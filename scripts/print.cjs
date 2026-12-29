// Print the same standalone HTML that will be delivered. No external assets.
const fs = require("node:fs");
const path = require("node:path");
// Prefer the skill's Node environment, then try the caller's workspace.
function loadPlaywright() {
  let modulePath;
  try {
    modulePath = require.resolve("playwright");
  } catch {
    modulePath = require.resolve("playwright", {paths: [process.cwd()]});
  }
  return require(modulePath);
}

async function launchBrowser() {
  const { chromium } = loadPlaywright();
  const failures = [];
  for (const options of [{channel: "chrome"}, {}]) {
    try {
      return await chromium.launch({headless: true, ...options});
    } catch (error) {
      failures.push(error.message);
    }
  }
  throw new Error("Could not launch Chrome or Playwright Chromium.\n" + failures.join("\n"));
}

async function printResume(input, review) {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage({ javaScriptEnabled: false, serviceWorkers: "block" });
    await page.route("**/*", route => route.abort());
    await page.setContent(fs.readFileSync(input, "utf8"));
    await page.evaluate(() => document.fonts.ready);
    const widths = {};
    for (const width of [320, 390, 1024]) {
      await page.setViewportSize({ width, height: 900 });
      const metrics = await page.evaluate(() => ({
        width: document.documentElement.scrollWidth,
        loaded: [...document.images].every(img => img.naturalWidth > 0)
      }));
      if (metrics.width > width || !metrics.loaded)
        throw new Error("HTML overflow or missing image at " + width + "px");
      if (width === 390)
        await page.screenshot({path: path.join(review, "mobile.png"), fullPage: true});
      widths[width] = metrics.width;
    }
    await page.emulateMedia({media: "print"});
    await page.pdf({path: path.join(review, "browser-print.pdf"), format: "A4",
      printBackground: true, preferCSSPageSize: true, displayHeaderFooter: false, tagged: true});
    fs.writeFileSync(path.join(review, "widths.json"), JSON.stringify(widths));
  } finally {
    await browser.close();
  }
}
printResume(...process.argv.slice(2)).catch(error => { console.error(error); process.exitCode = 1; });
