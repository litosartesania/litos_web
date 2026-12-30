// Only build a downloadable static review artifact. No hosted/public deployment.
import { cpSync,readFileSync,writeFileSync,rmSync } from 'node:fs';
const dir='preview';
rmSync(dir,{recursive:true,force:true});
cpSync('_site',dir,{recursive:true});
const contactPages=['index.html','funerario.html','mobiliario.html','grabados.html'];
for(const page of contactPages){
 let html=readFileSync(dir+'/'+page,'utf8');
 if ((html.match(/<form\b/g)||[]).length!==1 || !html.includes('data-litos-contact')) throw new Error('One public contact form required');
 html=html.replace(/(<form\b[^>]*?)\saction="https:\/\/docs\.google\.com\/forms\/d\/e\/[\w-]+\/formResponse"\s+method="POST" target="_blank" rel="noopener noreferrer"/,'$1 data-litos-contact-preview inert aria-hidden="true"');
 html=html.replace('<button type="submit">','<button type="submit" disabled>');
 if(/<form\b[^>]*\saction=/i.test(html) || !html.includes('data-litos-contact-preview inert') || !html.includes('type="submit" disabled')) throw new Error('Offline preview must be inert');
 html=html.replace('</body>','<div role="status" style="position:fixed;bottom:0;left:0;z-index:2147483647;padding:.5rem;background:#251f1b;color:white;font:12px Arial,sans-serif">LITOS · PREVISUALIZACIÓN · NO ENVÍA DATOS</div></body>');
 writeFileSync(dir+'/'+page,html);
}
console.log(`OFFLINE PREVIEW READY — ${contactPages.length} sanitized local review forms disabled`);
