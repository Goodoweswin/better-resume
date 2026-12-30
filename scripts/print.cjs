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

async function launchBrowser(zh) {
  const { chromium } = loadPlaywright();
  const failures = [];
  for (const options of [{channel: "chrome"}, {}]) {
    try {
      return await chromium.launch({headless: true, ...options});
    } catch (error) {
      failures.push(error.message);
    }
  }
  throw new Error((zh ? "无法启动 Chrome 或 Playwright Chromium。" : "Could not launch Chrome or Playwright Chromium.") + "\n" + failures.join("\n"));
}

async function printResume(input, review, paper = "A4", lang = "en") {
  const zh = lang === "zh";
  const browser = await launchBrowser(zh);
  try {
    const page = await browser.newPage({ javaScriptEnabled: false, serviceWorkers: "block" });
    await page.route("**/*", route => route.abort());
    await page.setContent(fs.readFileSync(input, "utf8"));
    await page.evaluate(() => document.fonts.ready);
    // Chromium encodes non-ASCII URL paths and adds a slash to bare domains.
    const links = await page.evaluate(() => Array.from(document.querySelectorAll("main a"), a => a.href));
    fs.writeFileSync(path.join(review, "browser-links.json"), JSON.stringify(links));
    const widths = {};
    for (const width of [320, 390, 1024]) {
      await page.setViewportSize({ width, height: 900 });
      const metrics = await page.evaluate(() => ({
        width: document.documentElement.scrollWidth,
        loaded: [...document.images].every(img => img.naturalWidth > 0)
      }));
      if (metrics.width > width || !metrics.loaded)
        throw new Error(zh ? (`在 ${width}px 下出现网页横向溢出或图片缺失。`) : "HTML overflow or missing image at " + width + "px");
      if (width === 390) {
        // Capture the resume itself. A short document can leave repeated browser
        // tiles below the content in a full viewport screenshot.
        await page.locator("main").screenshot({path: path.join(review, "mobile.png")});
      }
      widths[width] = metrics.width;
    }
    await page.emulateMedia({media: "print"});
    await page.pdf({path: path.join(review, "browser-print.pdf"), format: paper,
      printBackground: true, preferCSSPageSize: true, displayHeaderFooter: false, tagged: true});
    fs.writeFileSync(path.join(review, "widths.json"), JSON.stringify(widths));
  } finally {
    await browser.close();
  }
}
printResume(...process.argv.slice(2)).catch(error => { console.error(error); process.exitCode = 1; });
