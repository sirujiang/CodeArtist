'use strict';
const main=document.querySelector('#main');
const page=document.body.dataset.page;
const series=window.SERIES;
const dialog=document.querySelector('#viewer');
const escapeHTML=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const img=(src,alt,cls='',lazy=true)=>`<img class="${cls}" src="${escapeHTML(src)}" alt="${escapeHTML(alt)}" ${lazy?'loading="lazy" decoding="async"':'fetchpriority="high"'}>`;
const playIcon='<span class="play-icon" aria-hidden="true"><svg viewBox="0 0 18 20"><path d="M1 1 17 10 1 19Z"/></svg></span>';
function cards(){return '<div class="campaign-grid">'+series.map(s=>`<article class="campaign"><a class="campaign-image ${s.layout==='portrait'?'portrait':''}" href="${s.url}" aria-label="Explore ${s.title}">${s.layout==='portrait'?'<span class="triptych">'+[0,4,7].map(i=>img(s.works[i].image,s.works[i].title)).join('')+'</span>':img(s.cover,s.title+' — generated film frame')}</a><div class="campaign-caption"><div><h2><a href="${s.url}">${s.title}</a></h2><p>${s.subtitle}</p></div><a class="underlink" href="${s.url}">EXPLORE</a></div></article>`).join('')+'</div>';}
let opener=null;
function showFilm(s,w){
 opener=document.activeElement;
 document.querySelector('#viewer-title').textContent=w.title;
 document.querySelector('#viewer-series').textContent=s.title;
 const stage=document.querySelector('#viewer-stage');stage.replaceChildren();
 const v=document.createElement('video');v.src=w.video;v.poster=w.image||s.cover;v.controls=true;v.playsInline=true;v.preload='metadata';
 v.addEventListener('error',()=>{const p=document.createElement('p');p.className='video-error';p.textContent='Unable to play this film in your browser. ';const a=document.createElement('a');a.href=w.video;a.textContent='Open the video file';p.append(a);stage.append(p);},{once:true});
 stage.append(v);dialog.showModal();document.body.style.overflow='hidden';v.play().catch(()=>{});
}
document.querySelector('.close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('close',()=>{dialog.querySelector('video')?.pause();document.querySelector('#viewer-stage').replaceChildren();document.body.style.overflow='';opener?.focus();});
dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();}});
const menu=document.querySelector('.menu-toggle'),nav=document.querySelector('#main-nav');
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',open?'Close navigation':'Open navigation');menu.textContent=open?'CLOSE':'MENU';nav.classList.toggle('open',open);});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){menu.click();menu.focus();}});
if(page==='home'){
 const short = {
   title: 'The Lantern',
   image: 'assets/shorts/the-lantern.jpg',
   video: 'assets/shorts/the-lantern.mp4'
 };
 const versions = [
   {...short, model:'GPT-6.3 Astra'},
   {title:short.title, model:'DeepSeek V4.1 Flash', image:'assets/shorts/the-lantern-flash.jpg', video:'assets/shorts/the-lantern-flash.mp4'}
 ];
 const spotlight = `
   <section class="spotlight" id="the-lantern" aria-labelledby="short-title">
     <button class="short-poster" aria-label="Play The Lantern">
       ${img(short.image,'A pelican and a rabbit share a light on a snowy street','',false)}
       ${playIcon}
     </button>
     <div class="short-copy">
       <p class="eyebrow">Featured short &nbsp; / &nbsp; CodeArtist</p>
       <h2 id="short-title">${short.title}</h2>
       <p>On Christmas Eve, a pelican stops to light a little rabbit’s lantern. Then the wind picks up.</p>
       <div class="versions" role="group" aria-label="Choose the model">
         ${versions.map((v,i)=>`<button type="button" aria-pressed="${!i}">${v.model}</button>`).join('')}
       </div>
       <button class="button" id="play-short">Watch the film</button>
     </div>
   </section>`;
 const research = `
   <section class="spotlight" id="research" aria-labelledby="research-title">
     <a class="research-poster" href="science.html" aria-label="Explore scientific illustrations">
       ${img('assets/research-cover.webp','A colored pencil rocket climbs above the mountains between a ringed planet and a satellite.')}
     </a>
     <div class="short-copy">
       <p class="eyebrow">Research &nbsp; / &nbsp; CodeArtist</p>
       <h2 id="research-title">Scientific Illustration</h2>
       <p>From a single cell to a satellite, see the same shapes in pencil, ink and watercolor.</p>
       <p class="research-count">200 Shapes × 8 Styles</p>
       <a class="button" href="science.html">Explore the gallery</a>
     </div>
   </section>`;
 main.innerHTML=`<section class="brand-cover" aria-label="CodeArtist"><h1 class="sr-only">CodeArtist — Executable Programs as Transferable Art</h1>${img('assets/codeartist-cover.png','CodeArtist — pelican artwork, woven fabric and painterly textures','',false)}<div class="brand-cover-actions"><a class="button" href="series.html">Discover the collections</a></div></section>${research}<section class="collection-intro"><p class="eyebrow">THE WORLD OF CODEARTIST</p><h2>A shared imagination.<br>A world of expressions.</h2><p>Artistic styles written as programs, carried across scenes.<br>Discover the films, from the first frame to the last.</p></section>${spotlight}${cards()}<section class="feature">${img(series[1].cover,'A pelican riding through a painted still life','feature-art')}<div class="feature-copy"><p class="eyebrow">CAN CODE CARRY ARTISTIC STYLE?</p><h2>Executable Programs<br>as Transferable Art</h2><p>CodeArtist represents artistic styles as reusable, transferable, and improvable programs, separating palette, brushwork, and texture from scene content and motion.</p><a class="button solid" href="https://arxiv.org/abs/2611.38908" target="_blank" rel="noopener">Read the paper</a></div></section>`;
 const section = document.querySelector('#the-lantern');
 let selected=versions[0];
 const switches=section.querySelectorAll('.versions button');
 switches.forEach((button,i)=>button.addEventListener('click',()=>{
   selected=versions[i];
   switches.forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
   section.querySelector('.short-poster img').src=selected.image;
   section.querySelector('.short-poster').setAttribute('aria-label','Play The Lantern by '+selected.model);
 }));
 const playShort=()=>showFilm({title:selected.model+' · CodeArtist · Lashley'},selected);
 section.querySelectorAll('#play-short,.short-poster').forEach(button=>button.addEventListener('click',playShort));
 if(location.hash==='#watch-the-lantern'){
   section.querySelector('#play-short').focus({preventScroll:true});
   section.scrollIntoView({block:'center',behavior:'instant'});
   playShort();
   history.replaceState(null,'','#the-lantern');
 }
}else if(page==='series'){
 main.innerHTML='<section class="overview"><p class="eyebrow">CODEARTIST</p><h1>The Collections</h1><p>Explore four series of program-generated films.</p></section>'+cards();
}else{
 const s=series.find(x=>x.id===page);
 if(!s)throw new Error('Unknown collection');
 const next=series[(series.indexOf(s)+1)%series.length];
 main.innerHTML=`<section class="detail-hero"><div class="detail-title"><p class="eyebrow">A CODEARTIST COLLECTION</p><h1>${s.title}</h1><p class="subtitle">${s.subtitle}</p>${s.fullFilm?'<button class="button solid full-film">Watch the full film</button>':'<a class="button" href="#films">Explore the films</a>'}</div>${img(s.cover,s.title+' — selected film frame','detail-visual '+s.layout,false)}</section><section class="detail-intro"><p class="eyebrow">ABOUT THE COLLECTION</p><p>${s.description}</p></section><section class="library" id="films"><div class="library-heading"><h2>The films</h2><span>${s.works.length} films</span></div><div class="works ${s.layout}"></div></section><section class="next-collection"><a class="underlink" href="series.html">ALL COLLECTIONS</a><a href="${next.url}"><span class="eyebrow">EXPLORE NEXT</span><h2>${next.title}</h2></a></section>`;
 document.querySelector('.full-film')?.addEventListener('click',()=>showFilm(s,{title:s.title+' — Full film',video:s.fullFilm,image:s.cover}));
 const grid=document.querySelector('.works');
 for(const w of s.works){const article=document.createElement('article');article.innerHTML=`<button class="work-image" aria-label="Play ${escapeHTML(w.title)}">${img(w.image,w.title+' — actual video frame')}${playIcon}</button><div class="work-caption"><div><h3>${escapeHTML(w.title)}</h3><p>${escapeHTML(w.meta)}</p></div><span class="duration">${w.duration}s</span></div>`;article.querySelector('button').addEventListener('click',()=>showFilm(s,w));grid.append(article);}
}
document.querySelectorAll('#main-nav a').forEach(a=>{if(a.getAttribute('href')===series.find(s=>s.id===page)?.url)a.setAttribute('aria-current','page');});
document.querySelector('body').id='top';
