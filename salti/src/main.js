(function(){
  /* A. Aparecer ao descer */
  var els=document.querySelectorAll('.rv,.draw:not(.on)');
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}})},{threshold:.15,rootMargin:'0px 0px -6% 0px'});
    els.forEach(function(el){io.observe(el)});
  }else els.forEach(function(el){el.classList.add('on')});

  /* B. Polaroid sobe ligeiramente ao descer (só computador) */
  var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,tape=document.querySelector('.pic-tape');
  if(!reduce&&matchMedia('(min-width:901px)').matches){
    var tick=false;
    addEventListener('scroll',function(){
      if(tick)return;tick=true;
      requestAnimationFrame(function(){var y=Math.min(scrollY,innerHeight);
        tape.style.translate='0 '+(-y*.12)+'px';tick=false});
    },{passive:true});
  }

  /* C. Formulário de email */
  document.getElementById('form').addEventListener('submit',function(e){
    e.preventDefault();var em=document.getElementById('email'),m=document.getElementById('msg');
    if(!em.checkValidity()){m.textContent='Esse email não parece completo.';em.focus();return}
    m.textContent='Isto é uma proposta de design: o formulário ainda não está ligado e nada foi enviado.';
  });
})();
