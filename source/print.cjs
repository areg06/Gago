const {chromium}=require('playwright')
const path=require('path')
const {pathToFileURL}=require('url')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try {
  const page=await browser.newPage()
  await page.goto(pathToFileURL(path.resolve(__dirname,'../kinematik_hashvark.html')).href)
  await page.locator('a[href]').evaluateAll(links=>links.forEach(link=>{
    link.href=new URL(link.getAttribute('href'),'https://areg06.github.io/Gago/').href
  }))
  await page.emulateMedia({media:'print'})
  await page.evaluate(()=>document.fonts.ready)
  console.log(await page.locator('.sheet').evaluateAll(e=>e.map(node=>[node.id,node.scrollHeight,Math.max(...[...node.querySelectorAll('.eq,.tablebox')].map(el=>el.scrollWidth-el.clientWidth))])))
  await page.pdf({path:path.resolve(__dirname,'../hashvark.pdf'),preferCSSPageSize:true,printBackground:true,tagged:true})
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
