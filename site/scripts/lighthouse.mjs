import { launch } from "chrome-launcher";
import lighthouse from "lighthouse";
const chrome = await launch({ chromeFlags: ["--headless", "--no-sandbox"] });
try {
  const { lhr } = await lighthouse("http://localhost:3287/", {
    port: chrome.port,
    onlyCategories: ["performance", "accessibility"],
    logLevel: "error",
  });
  const scores = Object.values(lhr.categories).map((c) => [c.title, c.score]);
  console.log(
    scores,
    lhr.audits["largest-contentful-paint"].displayValue,
    lhr.audits["cumulative-layout-shift"].displayValue,
  );
  if (scores.some(([, score]) => score < 0.9)) process.exitCode = 1;
} finally {
  await chrome.kill();
}
