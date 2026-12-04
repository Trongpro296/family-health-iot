const {chromium}=require('C:/Users/Admin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 const page=await browser.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1.5});
 await page.goto('http://127.0.0.1:8501',{waitUntil:'domcontentloaded'});
 await page.getByText('Nhịp mạch ước tính',{exact:true}).waitFor({timeout:60000});
 await page.getByText('Tự cập nhật',{exact:true}).click();
 await page.waitForTimeout(1000);
 await page.screenshot({path:__dirname+'/images/web-current-overview.png'});
 await page.getByRole('tab',{name:'Dữ liệu thô',exact:true}).click();
 await page.waitForTimeout(800);
 await page.locator('[role="tabpanel"]:visible').screenshot({path:__dirname+'/images/web-current-raw.png'});
 console.log(JSON.stringify({url:'http://127.0.0.1:8501',source:'Minh họa',title:await page.title(),screenshots:2,hardwareEvidence:false}));
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
