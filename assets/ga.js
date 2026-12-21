// 방문자 수 재기(구글 애널리틱스). 진짜 홈페이지에서만 보내고, 성함·연락처 같은 신청 내용은 보내지 않는다
(function(){
 if(!/(^|\.)befreeherekr\.com$/.test(location.hostname)||/Headless/.test(navigator.userAgent))return;
 var ID='G-H2ELYNYBLE',s=document.createElement('script');
 window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};
 gtag('js',new Date());gtag('config',ID,{allow_google_signals:false,allow_ad_personalization_signals:false});
 s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="tel:"]');if(a)gtag('event','phone_click')},true);
})();
