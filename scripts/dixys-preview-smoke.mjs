/** Local-only Dixy's browser smoke test. No third-party test dependencies.
 * Start Vite and a dedicated headless Chrome with remote debugging enabled.
 * DIXYS_PREVIEW_URL defaults to the explicit Vite index.html route.
 * DIXYS_CDP_URL points to that dedicated browser, not your personal browser.
 * Optional DIXYS_SCREENSHOT_DIR writes review screenshots outside the source tree.
 */
import assert from 'node:assert/strict';
import fs from 'node:fs';
const base=process.env.DIXYS_PREVIEW_URL || 'http://127.0.0.1:5173/review/dixiescolne/index.html';
const cdp=process.env.DIXYS_CDP_URL || 'http://127.0.0.1:9229';
const screenshotDir=process.env.DIXYS_SCREENSHOT_DIR;
const target=await(await fetch(cdp+'/json/new?about:blank',{method:'PUT'})).json();
const ws=new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});});
let serial=0;const pending=new Map();
ws.addEventListener('message',event=>{const data=JSON.parse(event.data);if(!data.id)return;const task=pending.get(data.id);if(!task)return;pending.delete(data.id);if(data.error)task.reject(new Error(JSON.stringify(data.error)));else task.resolve(data.result);});
function call(method,params={}){return new Promise((resolve,reject)=>{const id=++serial;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});}
async function evaluate(expression){const response=await call('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(response.exceptionDetails)throw new Error(JSON.stringify(response.exceptionDetails));return response.result.value;}
async function until(expression){for(let i=0;i<80;i++){if(await evaluate(`Boolean(${expression})`))return;await new Promise(r=>setTimeout(r,100));}throw new Error('Timed out: '+expression);}
async function viewport(width){await call('Emulation.setDeviceMetricsOverride',{width,height:950,deviceScaleFactor:1,mobile:false});}
async function route(route){await evaluate(`location.hash=${JSON.stringify('#/'+(route==='home'?'':route))}`);await until(`document.querySelector('main h1') && document.title.includes(${JSON.stringify(route==='home'?"Dixy's Colne":route[0].toUpperCase()+route.slice(1))})`);await evaluate('document.fonts.ready.then(()=>true)');}
async function images(){return evaluate(`Promise.all([...document.querySelectorAll('img')].map(async image=>{image.loading='eager';try{await image.decode();}catch{}return {src:image.getAttribute('src'),width:image.naturalWidth};}))`);}
async function screen(name,width){if(!screenshotDir)return;fs.mkdirSync(screenshotDir,{recursive:true});const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:0,y:0,width,height:Math.min(await evaluate('document.documentElement.scrollHeight'),1700),scale:1}});fs.writeFileSync(screenshotDir+'/'+name+'.png',Buffer.from(shot.data,'base64'));}
try{
 await call('Page.enable');await call('Runtime.enable');await viewport(1440);await call('Page.navigate',{url:base});await until('document.readyState === "complete" && !!document.querySelector(".promo")');
 assert.equal(await evaluate('document.querySelectorAll(".promo").length'),3);
 for(const width of [1440,768,390,320]){
  await viewport(width);
  for(const name of ['home','menu','about','contact']){
   await route(name);
   const img=await images();assert(img.every(i=>i.width>0),JSON.stringify({name,width,img}));
   assert(await evaluate('document.documentElement.scrollWidth<=innerWidth'),name+' overflow at '+width);
   const clipped=await evaluate(`[...document.querySelectorAll('main h1, main h2, main h3, main p, main input, main textarea')].filter(el=>{const r=el.getBoundingClientRect();return r.width && (r.left < -1 || r.right > innerWidth+1)}).map(el=>({tag:el.tagName,text:el.textContent.slice(0,50),right:el.getBoundingClientRect().right}))`);
   assert.equal(clipped.length,0,JSON.stringify({name,width,clipped}));
   if(width===390 && ['about','contact'].includes(name))await screen('dixys-'+name+'-390',width);
   if(width===1440&&name==='home')await screen('dixys-home-1440',width);
  }
 }
 await viewport(1440);await route('menu');
 assert.equal(await evaluate('document.querySelectorAll("#menu-items .meal-card").length'),10);
 await evaluate(`document.querySelector('[data-category="All"]').click()`);
 assert.equal(await evaluate('document.querySelectorAll("#menu-items .meal-card").length'),106);
 await evaluate(`document.querySelector('[data-category="Pizzas"]').click()`);
 assert.equal(await evaluate('document.querySelectorAll("#menu-items .meal-card").length'),21);
 await evaluate(`document.querySelector('[data-view="list"]').click()`);
 assert.equal(await evaluate('document.querySelector("#menu-items").className'),'menu-items list');
 assert.equal(await evaluate(`document.querySelector('[data-view="list"]').getAttribute('aria-pressed')`),'true');
 await evaluate(`const search=document.getElementById('menu-search');search.value='Margherita';search.dispatchEvent(new Event('input',{bubbles:true}))`);
 assert.equal(await evaluate('document.querySelectorAll("#menu-items .meal-card").length'),1);
 await evaluate(`document.getElementById('menu-search').value='no matching product';document.getElementById('menu-search').dispatchEvent(new Event('input',{bubbles:true}))`);
 assert(await evaluate('!!document.querySelector(".menu-empty")'));
 await evaluate(`document.querySelector('[data-reset-menu]').click()`);
 assert.equal(await evaluate('document.querySelectorAll("#menu-items .meal-card").length'),106);
 assert.equal(await evaluate('document.activeElement.id'),'menu-search');
 await evaluate(`document.querySelector('[data-category="Wraps"]').click()`);
 for(const width of [1440,768,390,320]){await viewport(width);assert(await evaluate('document.documentElement.scrollWidth<=innerWidth'),'List view overflow at '+width);}
 await viewport(390);await images();await screen('dixys-menu-list-390',390);
 await evaluate(`document.querySelector('[data-view="grid"]').click()`);assert.equal(await evaluate('document.querySelector("#menu-items").className'),'menu-items grid');await screen('dixys-menu-grid-390',390);
 await route('contact');await evaluate(`document.getElementById('contact-name').value='Preview Test';document.getElementById('contact-email').value='preview@example.invalid';document.getElementById('contact-message').value='Testing the visual form only';document.getElementById('demo-contact-form').requestSubmit()`);
 assert.equal(await evaluate('document.getElementById("form-status").textContent'),'Demo only: no message has been sent.');
 await evaluate(`document.getElementById('menu-toggle').click()`);assert.equal(await evaluate('document.getElementById("menu-toggle").getAttribute("aria-expanded")'),'true');
 await call('Input.dispatchKeyEvent',{type:'keyDown',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});
 assert.equal(await evaluate('document.getElementById("menu-toggle").getAttribute("aria-expanded")'),'false');
 assert.equal(await evaluate('document.activeElement.id'),'menu-toggle');
 console.log('PASS: four pages at 1440/768/390/320px; all image decodes; no page/text overflow; three homepage banners; 106 menu entries; category filters; search and empty reset; grid/list; no-send form; mobile navigation and Escape focus.');
} finally {ws.close();await fetch(cdp+'/json/close/'+target.id);}
