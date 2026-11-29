const {chromium}=require("playwright");
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH || undefined,headless:true,args:["--no-sandbox"]});
 const page=await browser.newPage();
 await page.goto(require("url").pathToFileURL(require("path").join(__dirname, "proof.html")).href);
 await page.evaluate(()=>document.fonts.ready);
 await page.pdf({path:"seven_vote_bounds.pdf",printBackground:true,preferCSSPageSize:true,displayHeaderFooter:true,headerTemplate:"<span></span>",footerTemplate:'<div style="width:100%;margin:0 21mm;font:8px Arial;color:#526668;display:flex;justify-content:space-between"><span>SEVEN-VOTE PLURALITY · RESEARCH NOTE</span><span class="pageNumber"></span></div>'});
 await browser.close();
})();
