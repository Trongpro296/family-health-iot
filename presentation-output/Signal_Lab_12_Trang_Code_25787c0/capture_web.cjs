const {chromium}=require('C:/Users/Admin/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
 const b=await chromium.launch({headless:true,channel:'msedge'});
 const p=await b.newPage({viewport:{width:1440,height:1080},deviceScaleFactor:1.5});
 await p.goto('http://127.0.0.1:8523',{waitUntil:'domcontentloaded'});
 await p.getByText('Nhịp mạch ước tính',{exact:true}).waitFor({timeout:60000});
 await p.getByText('Tự cập nhật',{exact:true}).click();
 await p.waitForTimeout(1200);
 await p.screenshot({path:__dirname+'/images/web-overview-25787c0.png'});
 await p.getByRole('tab',{name:'Dữ liệu',exact:true}).click();
 await p.waitForTimeout(1000);
 await p.locator('[role="tabpanel"]:visible').screenshot({path:__dirname+'/images/web-data-25787c0.png'});
 console.log('Captured current four-tab web, Minh hoa only; no production writes.');
 await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
