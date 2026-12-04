const { chromium }=require('C:/Users/Admin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const path=require('path');
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 const page=await browser.newPage({viewport:{width:1440,height:900},deviceScaleFactor:1});
 await page.goto('http://127.0.0.1:8517',{waitUntil:'domcontentloaded'});
 await page.getByText('Nhịp mạch ước tính',{exact:true}).waitFor({timeout:60000});
 await page.getByRole('checkbox',{name:'Tự cập nhật'}).uncheck().catch(()=>{});
 await page.waitForTimeout(1600);
 await page.screenshot({path:path.join(__dirname,'../images/dashboard-demo.png')});
 console.log('Captured local Streamlit, default Minh họa source, 1440x900');
 await browser.close();
})().catch(e=>{console.error(e.message);process.exit(1)});
