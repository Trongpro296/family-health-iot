const {chromium}=require('C:/Users/Admin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 const page=await browser.newPage({viewport:{width:1440,height:1080},deviceScaleFactor:1.5});
 await page.goto('http://127.0.0.1:8521',{waitUntil:'domcontentloaded'});
 await page.getByText('Nhịp mạch ước tính',{exact:true}).waitFor({timeout:60000});
 await page.getByText('Tự cập nhật',{exact:true}).click();
 await page.waitForTimeout(1800);
 await page.screenshot({path:__dirname+'/figures/dashboard-demo.png'});
 await page.getByRole('tab',{name:'Dữ liệu thô',exact:true}).click();
 await page.getByRole('tab',{name:'Dữ liệu thô',exact:true}).scrollIntoViewIfNeeded();
 await page.waitForTimeout(1500);
 await page.locator('[role="tabpanel"]:visible').screenshot({path:__dirname+'/figures/dashboard-raw.png'});
 await browser.close();
 console.log('Captured current web.py in Minh họa mode; no hardware/database claim.');
})().catch(e=>{console.error(e);process.exit(1)});
