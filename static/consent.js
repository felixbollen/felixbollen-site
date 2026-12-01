(function(){
var ID='G-3VN4R2HG3F',K='fb-consent',D=document,W=window;
function get(){try{return localStorage.getItem(K)}catch(e){return null}}
function set(v){try{localStorage.setItem(K,v)}catch(e){}}
var loaded=false;
function load(){
  if(loaded)return;loaded=true;
  W.dataLayer=W.dataLayer||[];W.gtag=function(){dataLayer.push(arguments)};
  gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'granted'});
  gtag('js',new Date());
  // remember which application link someone first arrived through, so later visits stay attributed
  var q=new URLSearchParams(location.search),co=null;
  try{if(q.get('utm_medium')==='application'){localStorage.setItem('fb-co',q.get('utm_source'))}co=localStorage.getItem('fb-co')}catch(e){}
  if(co)gtag('set','user_properties',{application_company:co});
  gtag('config',ID,{anonymize_ip:true});
  D.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');if(!a)return;var h=a.getAttribute('href')||'';
    if(h.indexOf('mailto:')===0)gtag('event','contact_email_click',{link_url:h});
    else if(/linkedin\.com/.test(h))gtag('event','linkedin_click',{link_url:h});
    else if(/\.pdf($|\?)/.test(h))gtag('event','case_study_pdf',{file_name:h.split('/').pop()});
  },true);
  var s=D.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;D.head.appendChild(s);
}
function clearGa(){
  D.cookie.split(';').forEach(function(c){var n=c.split('=')[0].trim();if(/^_ga/.test(n)){
    ['',';domain=.felixbollen.com',';domain=felixbollen.com'].forEach(function(d){D.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/'+d})}});
}
var de=(D.documentElement.lang||'').indexOf('de')===0;
var T=de?{m:'Darf ich anonym messen, wie diese Seite genutzt wird? (Google Analytics, nur mit Ihrer Zustimmung)',a:'Akzeptieren',r:'Ablehnen'}
        :{m:'May I measure how this site is used? Anonymous stats via Google Analytics, only with your OK.',a:'Accept',r:'Decline'};
function banner(){
  if(D.getElementById('cb'))return;
  var b=D.createElement('div');b.id='cb';b.setAttribute('role','dialog');b.setAttribute('aria-label','Cookies');
  b.innerHTML='<p>'+T.m+'</p><div><button data-v="0">'+T.r+'</button><button data-v="1" class="y">'+T.a+'</button></div>';
  b.onclick=function(e){var v=e.target.getAttribute('data-v');if(v===null)return;set(v==='1'?'yes':'no');b.remove();if(v==='1')load();else clearGa()};
  D.body.appendChild(b);
}
var c=get();
if(c==='yes')load();else if(c!=='no')D.readyState==='loading'?D.addEventListener('DOMContentLoaded',banner):banner();
D.addEventListener('click',function(e){if(e.target&&e.target.id==='cset'){e.preventDefault();set('');var d=D.getElementById('impd');if(d&&d.open)d.close();banner()}});
})();
