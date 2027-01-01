import sys,glob,re
OLD_FIT="function fit(){if(document.body.classList.contains('grid')){stage.style.transform='';return;}"
NEW_FIT="function fit(){var nar=window.innerWidth<900&&window.innerWidth<window.innerHeight;document.body.classList.toggle('list',nar);document.documentElement.style.setProperty('--z',((window.innerWidth-16)/1920).toFixed(4));if(nar){stage.style.transform='';stage.parentElement.style.height='';stage.parentElement.style.width='';slides.forEach(s=>s.style.display='flex');return;}if(document.body.classList.contains('grid')){stage.style.transform='';return;}"
OLD_SHOW="function show(n){i=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,k)=>s.style.display=k===i?'flex':'none');"
NEW_SHOW="function show(n){i=Math.max(0,Math.min(slides.length-1,n));if(document.body.classList.contains('list')){ctr.textContent=slides.length+' שקפים';return;}slides.forEach((s,k)=>s.style.display=k===i?'flex':'none');"
OLD_END="window.addEventListener('resize',fit);fit();"
NEW_END="window.addEventListener('resize',function(){fit();show(i);});window.addEventListener('pageshow',function(){fit();show(i);});window.addEventListener('load',function(){fit();show(i);});requestAnimationFrame(function(){fit();show(i);});fit();"
CSS_ADD="body.list .vwrap{height:auto!important;width:auto!important;overflow:visible;margin-top:56px} body.list .deck{position:static;transform:none!important;width:auto;height:auto;display:flex;flex-direction:column;align-items:center;gap:10px;padding-bottom:16px} body.list .deck>section{position:relative;display:flex!important;zoom:var(--z,.2)} body.list #prev,body.list #next,body.list #all{display:none} .deck{will-change:transform}"
def patch(t,dbl=False):
    n=0
    for a,b in [(OLD_FIT,NEW_FIT),(OLD_SHOW,NEW_SHOW),(OLD_END,NEW_END)]:
        if a in t: t=t.replace(a,b); n+=1
    css=CSS_ADD.replace("{","{{").replace("}","}}") if dbl else CSS_ADD
    anchor="body.grid .deck>section{{position:relative;zoom:.24}}" if dbl else "body.grid .deck>section{position:relative;zoom:.24}"
    if anchor in t and "body.list .vwrap" not in t: t=t.replace(anchor,anchor+"\n"+css); n+=1
    return t,n
if __name__=="__main__":
    cnt=0
    for p in sys.argv[1:]:
        t=open(p,encoding="utf-8").read()
        t2,n=patch(t, p.endswith("build.py"))
        if n: open(p,"w",encoding="utf-8").write(t2); cnt+=1
        if n!=4: print("partial",n,p)
    print("patched",cnt)
