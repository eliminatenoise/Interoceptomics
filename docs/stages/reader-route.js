import {allSteps} from './roadmap.js';

const route=new URLSearchParams(location.search).get('stage');
if(route && route.length<=512 && !/[#\s]/.test(route) &&
   allSteps.some(step=>step.id===route.split(/[/?]/,1)[0])){
  for(const link of document.querySelectorAll('[data-stage-return]')){
    const target=new URL('./',location.href);
    target.hash=route;
    link.href=target.href;
  }
  for(const link of document.querySelectorAll('[data-stage-reader]')){
    const target=new URL(link.href);
    target.searchParams.set('stage',route);
    link.href=target.href;
  }
}
