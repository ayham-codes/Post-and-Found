// Drives the running app (http://localhost:8000) through the main user flow and captures screenshots.
const { chromium } = require('playwright');
const OUT = process.argv[2] || 'docs/screenshots';
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  const shot = async (n) => { await page.waitForTimeout(500); await page.screenshot({ path: `${OUT}/${n}.png`, fullPage: false }); };
  await page.goto('http://localhost:8000/');
  await shot('01_login');
  await page.fill('input[name=email]', 'owner@example.com'); await page.fill('input[name=password]', 'Demo@1234');
  await page.click('#authBtn'); await page.waitForSelector('#app:not(.hidden)');
  // Content Studio
  await page.click('[data-view=studio]');
  await page.selectOption('select[name=platform]', 'instagram');
  await page.fill('textarea[name=topic]', 'our new mango cheesecake, fresh every morning');
  await page.fill('input[name=topic_ar]', 'تشيز كيك المانجو الجديد، طازة كل يوم الصبح');
  await page.click('#genBtn'); await page.waitForSelector('#genOut h2'); await shot('03_content_studio');
  await page.click('text=Approve');
  // Predictor
  await page.click('[data-view=predictor]');
  await page.selectOption('select[name=post_type]', 'Link'); await page.fill('input[name=hour]', '9');
  await page.click('#pForm button'); await page.waitForSelector('.big-prob'); await shot('04_predictor');
  // Campaign planner
  await page.click('[data-view=planner]');
  await page.fill('input[name=focus]', 'kunafa and oriental desserts');
  await page.click('#cBtn'); await page.waitForSelector('#cOut .kpi'); await shot('05_campaign_planner');
  await page.evaluate(() => window.scrollTo(0, 420)); await shot('05b_campaign_calendar');
  // Library: edit a post with a risky claim to show guardrails
  await page.click('[data-view=library]'); await page.waitForSelector('table');
  await page.locator('button.link', { hasText: /^Edit$/ }).first().click();
  await page.fill('textarea[name=caption_en]', 'Guaranteed the best in Egypt! Our sugar-free cake helps weight loss.');
  await page.click('#eForm button'); await page.waitForTimeout(800);
  await page.evaluate(() => window.scrollTo(0, 0)); await shot('06_content_library');
  // Log results for 3 posts via API to populate dashboard
  await page.evaluate(async () => {
    const t = localStorage.getItem('mm_token'), b = localStorage.getItem('mm_brand') || 1;
    const H = { 'Content-Type': 'application/json', Authorization: 'Bearer ' + t };
    const items = await (await fetch(`/api/brands/${b}/contents`, { headers: H })).json();
    const data = [[2400, 150, 22, 9], [1800, 61, 4, 2], [3100, 240, 35, 18]];
    for (let i = 0; i < 3; i++) await fetch(`/api/contents/${items[i + 1].id}/performance`, { method: 'POST', headers: H, body: JSON.stringify({ reach: data[i][0], likes: data[i][1], comments: data[i][2], shares: data[i][3] }) });
  });
  await page.click('[data-view=dashboard]'); await page.waitForSelector('.kpi'); await shot('02_dashboard');
  await page.click('[data-view=brands]'); await shot('07_brand_profiles');
  // Admin
  await page.click('#logoutBtn'); await page.waitForSelector('#auth:not(.hidden)');
  await page.fill('input[name=email]', 'admin@example.com'); await page.fill('input[name=password]', 'Admin@1234');
  await page.click('#authBtn'); await page.waitForSelector('#app:not(.hidden)');
  await page.click('[data-view=admin]'); await page.waitForSelector('.kpi'); await shot('08_admin_panel');
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
