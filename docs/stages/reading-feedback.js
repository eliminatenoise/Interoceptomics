// Highlight the word under the pointer without wrapping text nodes, intercepting
// clicks, or disturbing the browser's own selection and copy behavior.
if(window.Highlight && window.CSS?.highlights){
  document.documentElement.classList.add('word-feedback');
  const name='stage-word';
  let timer,previous=null;
  function clear(){
    clearTimeout(timer);previous=null;CSS.highlights.delete(name);
  }
  function find(event) {
    if(event.buttons>1 || !getSelection()?.isCollapsed || !(event.target instanceof Element) ||
       event.target.closest('input,textarea,select,canvas,[contenteditable=true]'))return clear();
    const caret=document.caretPositionFromPoint?.(event.clientX,event.clientY);
    const native=caret?null:document.caretRangeFromPoint?.(event.clientX,event.clientY);
    const text=caret?.offsetNode??native?.startContainer;
    if(text?.nodeType!==Node.TEXT_NODE || !event.target.contains(text))return clear();
    const str=text.data;
    let i=caret?.offset??native.startOffset;
    const word=/[\p{L}\p{N}\p{M}'’%-]/u;
    if(!word.test(str[i]||'') && i>0 && word.test(str[i-1]))i--;
    if(!word.test(str[i]||''))return clear();
    let start=i,end=i+1;
    while(start>0 && word.test(str[start-1]))start--;
    while(end<str.length && word.test(str[end]))end++;
    const range=new Range();range.setStart(text,start);range.setEnd(text,end);
    const inside=[...range.getClientRects()].some(r=>event.clientX>=r.left-1 && event.clientX<=r.right+1 &&
      event.clientY>=r.top-2 && event.clientY<=r.bottom+2);
    if(!inside)return clear();
    if(previous?.startContainer!==text||previous.startOffset!==start||previous.endOffset!==end){
      CSS.highlights.set(name,new Highlight(range));previous=range;
    }
  }
  document.addEventListener('pointermove',e=>{if(e.pointerType!=='touch'&&!e.buttons)find(e);},{passive:true});
  document.addEventListener('pointerdown',find,{passive:true});
  document.addEventListener('pointerup',e=>{find(e);if(e.pointerType==='touch')timer=setTimeout(clear,900);},{passive:true});
  document.addEventListener('pointercancel',clear);
  document.documentElement.addEventListener('pointerleave',e=>{if(e.pointerType!=='touch')clear();});
  document.addEventListener('selectionchange',()=>{if(!getSelection()?.isCollapsed)clear();});
  window.addEventListener('blur',clear);
}
