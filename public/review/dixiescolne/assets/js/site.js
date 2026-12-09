// Dixy's Colne concept preview: intentionally static. No checkout or real contact submission.
const main = document.getElementById('main');
const menuToggle = document.getElementById('menu-toggle');
const nav = document.getElementById('site-nav');
const iconArrow = '<span class="arrow-inline" aria-hidden="true">↗</span>';
let selectedCategory = 'Most popular';
let menuSearch = '';
const sampleCurrency = new Intl.NumberFormat('en-GB', { style: 'currency', currency: 'GBP' });

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, character => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[character]));
}
function productName(item) { return item.name.replace(/^\d+\)\s*/, ''); }
let menuDisplay = 'grid';

function mealCard(meal) {
  return `<article class="meal-card">
    <div class="meal-photo"><img src="${IMAGES[meal.image]}" alt="" width="627" height="627" loading="lazy"/><span class="meal-photo-tag">${escapeHtml(meal.category)}</span></div>
    <div class="meal-card-copy"><div><h3>${escapeHtml(productName(meal))}</h3><p>${escapeHtml(meal.description)}</p><span class="sample-description">Placeholder description · illustrative photo</span></div>
    <div class="meal-card-bottom"><span class="price-notice">Sample price</span><strong class="sample-price">${sampleCurrency.format(meal.samplePrice / 100)}</strong></div></div>
  </article>`;
}
function promo(slide, index) {
  const heading = index === 0 ? 'h1' : 'h2';
  const photo = `<img src="${IMAGES[slide.image]}" alt="${slide.alt}" width="627" height="627" ${index === 0 ? 'fetchpriority="high"' : 'loading="lazy"'}/>`;
  const visual = index === 0
    ? `<div class="ordering-preview"><span>DIXY’S COLNE · DESIGN PREVIEW</span>${photo}<strong>YOUR NEXT FAVOURITE.</strong><p>Big flavour. Wherever you are.</p><span>Explore the sample menu.</span></div>`
    : `${photo}<span class="round-stamp" aria-hidden="true">PICK YOUR<strong>✳</strong>FAVOURITE</span>`;
  return `<section class="promo promo-${slide.color} ${index === 0 ? 'promo-primary' : 'promo-secondary'}" aria-labelledby="promo-title-${index}"><div class="shell promo-layout"><div class="promo-copy"><div class="promo-meta"><span class="meta-line" aria-hidden="true"></span><span>${slide.top}</span></div><${heading} id="promo-title-${index}">${slide.title.split('\n').join('<br/>')}</${heading}><p>${slide.desc}</p><a href="#/menu" class="action-button action-light" ${index === 0 ? 'aria-describedby="ordering-demo-note"' : ''}>${slide.cta} ${iconArrow}</a>${index === 0 ? '<p class="hero-demo-note" id="ordering-demo-note">Design preview · sample menu and prices · no orders taken.</p>' : ''}</div><div class="${index === 0 ? 'phone-visual' : 'promo-visual'}">${visual}</div></div></section>`;
}
function homePage() {
  return `${promo(homepageBanners[0],0)}
    <div class="service-ribbon"><div class="shell ribbon-flex"><span>CHICKEN</span><i aria-hidden="true">✳</i><span>BURGERS</span><i aria-hidden="true">✳</i><span>PIZZA</span><i aria-hidden="true">✳</i><span>WRAPS</span></div></div>
    <section class="section favourites shell" aria-labelledby="favourites-title"><div class="section-heading"><div><span class="eyebrow">THE GOOD STUFF</span><h2 id="favourites-title">WHAT ARE YOU<br/><em>CRAVING?</em></h2></div><p>Pizza, a burger meal, chicken strips or a wrap? Explore four picks from the supplied menu, with illustrative photos and clearly labelled sample prices.</p></div><div class="featured-grid">${meals.map(mealCard).join('')}</div><div class="section-bottom"><a href="#/menu" class="action-button action-dark">Explore the sample menu ${iconArrow}</a></div></section>
    ${promo(homepageBanners[1],1)}
    <section class="section shell menu-discovery" aria-labelledby="discover-title"><div><span class="eyebrow">MAKE ROOM FOR YOUR FAVOURITES</span><h2 id="discover-title">MORE TO<br/><em>GET INTO.</em></h2><p>Find your flavour, browse by category and plan your next takeaway. Explore the sample menu while we prepare the full line-up.</p><a href="#/menu" class="action-button action-red">Discover the menu ${iconArrow}</a></div><div class="discovery-images"><img src="${IMAGES['shawarma.jpg']}" alt="Representative shawarma wrap" width="627" height="627" loading="lazy"/><img src="${IMAGES['strips.jpg']}" alt="Representative chicken strip meal" width="627" height="627" loading="lazy"/></div></section>
    ${promo(homepageBanners[2],2)}
    <section class="statement-section"><div class="shell statement-grid"><div><span class="eyebrow">DIXY’S COLNE</span><h2>YOUR TOWN.<br/>YOUR TAKEAWAY.</h2></div><div><p>A new online home for Dixy’s Colne, Lancashire. Explore the food and get a taste of what’s next.</p><p>Take a look around, discover the sample menu and get a feel for the food. This design preview is for browsing; no orders are taken here.</p><a class="text-link" href="#/about">About Dixy’s Colne ${iconArrow}</a></div></div></section>
    <section class="section shell home-location" aria-labelledby="location-title"><div><span class="eyebrow">FIND YOUR LOCAL</span><h2 id="location-title">SEE YOU<br/>IN COLNE.</h2><p>33 Market Street, Colne<br/>Lancashire, BB8 0LL</p><a class="text-link" href="#/contact">Find us &amp; get in touch ${iconArrow}</a></div><dl class="location-details"><div><dt>Visit us</dt><dd>33 Market Street, Colne, BB8 0LL.</dd></div><div><dt>Opening hours</dt><dd>Confirmed hours will appear here.</dd></div><div><dt>Get in touch</dt><dd>Telephone details await confirmation. Try the visual contact form in this preview.</dd></div></dl></section>`;
}
function pageHero({theme = '', eyebrow, title, description}) {
  return `<section class="subpage-hero ${theme}"><div class="shell"><span class="eyebrow eyebrow-light">${eyebrow}</span><h1>${title}</h1><p>${description}</p></div></section>`;
}
function filteredMenuItems() {
  const term = menuSearch.trim().toLocaleLowerCase('en-GB');
  return menuItems.filter(item =>
    (selectedCategory === 'All' || (selectedCategory === 'Most popular' ? item.popular : item.category === selectedCategory)) &&
    (!term || `${item.name} ${item.category}`.toLocaleLowerCase('en-GB').includes(term))
  );
}
function menuCountText() {
  const count = filteredMenuItems().length;
  return `${count} ${count === 1 ? 'item' : 'items'} · ${selectedCategory}${menuSearch.trim() ? ` · matching “${menuSearch.trim()}”` : ''}`;
}
function menuResultsMarkup() {
  const items = filteredMenuItems();
  return items.length ? items.map(mealCard).join('') : '<div class="menu-empty"><h3>No matches this time.</h3><p>Try another product name or explore all categories.</p><button type="button" class="action-button action-dark" data-reset-menu>Show all items</button></div>';
}
function menuPage() {
  const categories = ['Most popular', 'All', ...menuCategories];
  return `${pageHero({eyebrow:'TAKE YOUR PICK', title:'FIND YOUR <em>FLAVOUR.</em>', description:'From a pizza night to your next burger favourite. Explore the menu, one craving at a time.'})}
  <section class="shell menu-section"><div class="menu-intro"><div><span class="eyebrow">THE SAMPLE MENU</span><h2>GOOD FOOD.<br/>PLENTY OF CHOICE.</h2></div><p class="menu-note">Names and sample prices are transcribed from the supplied menu image. Prices are for this design preview, not a current offer. All descriptions are placeholders; photos are illustrative, not product-specific. Ingredients, allergens, sizes and availability need owner confirmation.</p></div>
  <div class="menu-browse-controls"><div class="menu-search"><label for="menu-search">Find something you fancy</label><input type="search" id="menu-search" placeholder="Search pizza, burgers, wraps…" value="${escapeHtml(menuSearch)}" autocomplete="off" aria-controls="menu-items"/></div><div class="view-switch" role="group" aria-label="Menu layout"><button type="button" data-view="grid" aria-pressed="${menuDisplay==='grid'}"><span aria-hidden="true">▦</span> Grid</button><button type="button" data-view="list" aria-pressed="${menuDisplay==='list'}"><span aria-hidden="true">☷</span> List</button></div></div>
  <div class="menu-toolbar"><div class="filter-tabs" role="group" aria-label="Menu categories">${categories.map(label=>`<button type="button" data-category="${escapeHtml(label)}" aria-pressed="${selectedCategory===label}" aria-controls="menu-items">${escapeHtml(label)}</button>`).join('')}</div></div>
  <p id="menu-result-count" class="menu-result-count" role="status" aria-live="polite" aria-atomic="true">${escapeHtml(menuCountText())}</p>
  <div id="menu-items" class="menu-items ${menuDisplay}">${menuResultsMarkup()}</div>
  <p class="menu-bottom-note">Just browsing. No basket, checkout or orders in this preview.</p></section>
  <section class="menu-end"><div class="shell cta-flex"><div><span class="eyebrow">A LITTLE MORE ABOUT US</span><h2>THIS IS<br/>DIXY’S COLNE.</h2></div><a class="action-button action-light" href="#/about">Get to know us ${iconArrow}</a></div></section>`;
}
function aboutPage() {
  return `${pageHero({theme:'subpage-hero-about', eyebrow:'A LITTLE ABOUT US', title:'LOCAL ROOTS.<br/><em>BIG FLAVOUR.</em>', description:'Dixy’s Colne · Market Street, Lancashire.'})}
  <section class="shell about-block"><div class="about-text"><span class="eyebrow">OUR STORY</span><h2>MADE FOR<br/>THE HUNGRY.</h2><p class="placeholder-note">Placeholder story · final copy to be supplied by the owner.</p><p>Lorem ipsum dolor sit amet, consectetur adipiscing elit. Morbi rutrum, massa et vehicula tristique, ligula quam convallis nunc, sit amet ultricies odio justo quis nisi.</p><p>Praesent ut ipsum at sapien tempus interdum. Nullam luctus vitae purus at pharetra. Sed sagittis augue vel ex ultrices varius. In blandit sem nec commodo dictum.</p><a class="text-link" href="#/menu">Find your next favourite ${iconArrow}</a></div><div class="about-photo"><img src="${IMAGES['shawarma.jpg']}" alt="Illustrative wrap photography" width="627" height="627" loading="lazy"/><span>FRESH LOOK. FAMILIAR FLAVOUR.</span></div></section>
  <section class="about-values"><div class="shell"><div class="section-heading"><div><span class="eyebrow">WHAT WE’RE ABOUT</span><h2>FOOD. FLAVOUR.<br/><em>GOOD COMPANY.</em></h2></div><p>Space for the Colne story, with final details still to come.</p></div><div class="about-values-grid"><article><h3>Our food</h3><p>Lorem ipsum dolor sit amet, consectetur adipiscing elit. Vivamus ac est non dolor bibendum pellentesque eget ac ligula. Integer eu arcu quis urna malesuada consectetur.</p></article><article><h3>Our neighbourhood</h3><p>Praesent ut ipsum at sapien tempus interdum. Nullam luctus vitae purus at pharetra. Duis vehicula, risus eu fermentum ultricies, mi nunc cursus eros.</p></article></div></div></section>
  <section class="cta-band"><div class="shell cta-flex"><div><span class="eyebrow">SOMETHING CAUGHT YOUR EYE?</span><h2>LET’S TALK FOOD.</h2></div><a href="#/contact" class="action-button action-light">Contact us ${iconArrow}</a></div></section>`;
}
function contactPage() {
  return `${pageHero({eyebrow:'FIND US. SAY HELLO.', title:'LET’S <em>TALK.</em>', description:'A question about Dixy’s Colne? Here’s where to find us and a preview of how to get in touch.'})}
  <section class="shell contact-grid"><div class="contact-aside"><span class="eyebrow">DIXY’S COLNE</span><h2>YOUR LOCAL.<br/>ON MARKET STREET.</h2><p>Find us in Colne, Lancashire. The address below comes from the supplied restaurant reference.</p><div class="contact-info"><strong>FIND US</strong><address>33 Market Street<br/>Colne, Lancashire<br/>BB8 0LL</address></div><div class="contact-info"><strong>PHONE &amp; OPENING HOURS</strong><span>Awaiting owner confirmation.</span></div><div class="contact-location-card"><span>FIND YOUR LOCAL</span><strong>33</strong><p>MARKET STREET<br/>COLNE · LANCASHIRE</p></div></div>
  <form id="demo-contact-form" class="contact-form" aria-describedby="contact-demo-note"><p class="form-eyebrow">DROP US A LINE</p><h2>Say hello.</h2><p id="contact-demo-note" class="contact-demo-note">Visual demo only. Messages are not sent or stored.</p><label for="contact-name">Your name <span aria-hidden="true">*</span></label><input id="contact-name" name="name" autocomplete="name" placeholder="Full name" required maxlength="120"/>
  <label for="contact-email">Email address <span aria-hidden="true">*</span></label><input id="contact-email" name="email" type="email" autocomplete="email" placeholder="you@example.com" required maxlength="254"/>
  <label for="contact-subject">What’s it about?</label><select id="contact-subject" name="subject"><option>General enquiry</option><option>Menu question</option><option>Feedback</option><option>Something else</option></select>
  <label for="contact-message">Your message <span aria-hidden="true">*</span></label><textarea id="contact-message" name="message" placeholder="Tell us what’s on your mind…" rows="6" minlength="5" maxlength="3000" required></textarea><button class="action-button action-red" type="submit">Preview message ${iconArrow}</button><p class="form-helper" id="form-status" role="status">Required fields are marked *. This preview cannot deliver messages.</p></form></section>`;
}
const routes={home:homePage,menu:menuPage,about:aboutPage,contact:contactPage};
function currentRoute(){const hash=location.hash.replace(/^#\/?/,'').split('?')[0].replace(/\/$/,'');return Object.hasOwn(routes,hash)?hash:'home';}
function closeMenu(){nav.classList.remove('is-open');menuToggle.classList.remove('is-open');menuToggle.setAttribute('aria-expanded','false');menuToggle.setAttribute('aria-label','Open navigation');}
function renderMenuPart() {
  document.querySelectorAll('[data-category]').forEach(button => button.setAttribute('aria-pressed',String(button.dataset.category === selectedCategory)));
  document.querySelectorAll('[data-view]').forEach(button => button.setAttribute('aria-pressed',String(button.dataset.view === menuDisplay)));
  const area = document.getElementById('menu-items');
  if (!area) return;
  area.className = `menu-items ${menuDisplay}`;
  area.innerHTML = menuResultsMarkup();
  document.getElementById('menu-result-count').textContent = menuCountText();
}
main.addEventListener('click', event => {
  const category = event.target.closest('[data-category]');
  const view = event.target.closest('[data-view]');
  const reset = event.target.closest('[data-reset-menu]');
  if (category) selectedCategory = category.dataset.category;
  else if (view) menuDisplay = view.dataset.view;
  else if (reset) {
    selectedCategory = 'All'; menuSearch = '';
    const search = document.getElementById('menu-search'); search.value = ''; search.focus();
  } else return;
  renderMenuPart();
});
main.addEventListener('input', event => {
  if (event.target.id !== 'menu-search') return;
  menuSearch = event.target.value;
  renderMenuPart();
});
function render(){const route=currentRoute();main.innerHTML=routes[route]();document.title=`${route==='home'?"Dixy's Colne":route[0].toUpperCase()+route.slice(1)+" | Dixy's Colne"} — Design Preview`;document.querySelectorAll('[data-nav]').forEach(a=>{const active=a.dataset.nav===route;a.classList.toggle('active',active);if(active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});closeMenu();if(route==='contact'){document.getElementById('demo-contact-form')?.addEventListener('submit',event=>{event.preventDefault();document.getElementById('form-status').textContent='Demo only: no message has been sent.';});}window.scrollTo({top:0,behavior:'instant'});}
menuToggle.addEventListener('click',()=>{const open=nav.classList.toggle('is-open');menuToggle.classList.toggle('is-open',open);menuToggle.setAttribute('aria-expanded',String(open));menuToggle.setAttribute('aria-label',open?'Close navigation':'Open navigation');});
window.addEventListener('hashchange',()=>{if(location.hash==='#main')return;render();main.focus({preventScroll:true});});
document.querySelector('.skip-link').addEventListener('click',event=>{event.preventDefault();main.focus();main.scrollIntoView({behavior:'auto'});});
document.addEventListener('keydown',e=>{if(e.key==='Escape' && nav.classList.contains('is-open')){closeMenu();menuToggle.focus();}});
document.getElementById('year').textContent=new Date().getFullYear();
// Never substitute or fabricate a logo; only show the genuine owner-supplied image if present.
const logo=document.getElementById('official-logo');if(logo.complete && logo.naturalWidth){document.getElementById('logo-awaiting').hidden=true;logo.style.display='block';}logo.addEventListener('load',()=>{document.getElementById('logo-awaiting').hidden=true;logo.style.display='block';});logo.addEventListener('error',()=>{logo.style.display='none';document.getElementById('logo-awaiting').hidden=false;});
render();
