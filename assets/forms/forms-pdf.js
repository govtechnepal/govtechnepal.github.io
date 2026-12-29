/* PDF of a form, laid out on A4 in the browser. Real text, shaped with the Mukta font, no picture of a page.
   Loaded only when someone presses the PDF button. */
(function(root){
"use strict";
var G=root.GTNForms;
function build(PDFDocument,fonts,form,values,done){
  var P=G.prepare(form),fs=form.size||12,LH=form.lh||1.62,LAND=!!form.land,W=LAND?841.89:595.28,H=LAND?595.28:841.89,MX=LAND?56:62,MT=48,MB=LAND?34:42,PG={size:"A4",layout:LAND?"landscape":"portrait",margin:0};
  var doc=new PDFDocument({size:"A4",layout:PG.layout,margin:0,autoFirstPage:true,info:{Title:form.title.ne,Creator:"GovTech Nepal"},lang:"ne"}),parts=[];
  doc.on("data",function(c){parts.push(c)});doc.on("end",function(){done(parts)});
  doc.registerFont("r",fonts.regular);doc.registerFont("b",fonts.bold);
  var y=MT,pages=1;
  function F(b,s){doc.font(b?"b":"r").fontSize(s)}
  function wid(t,b,s){F(b,s);return doc.widthOfString(t)}
  function dots(x,yy,w,s){if(w<2)return;doc.save().lineWidth(.75).lineCap("round").strokeColor("#222").dash(.01,{space:2.6}).moveTo(x+1,yy).lineTo(x+w-1,yy).stroke().undash().restore()}
  function put(t,x,base,b,s){F(b,s);doc.fillColor("#000").text(t,x,base-s*1.13,{lineBreak:false})}
  function rule(x1,yy,x2,w){doc.lineWidth(w||.7).strokeColor("#000").moveTo(x1,yy).lineTo(x2,yy).stroke()}
  function tick(x,base,s){doc.save().lineWidth(1.4).lineCap("round").lineJoin("round").strokeColor("#000").moveTo(x+s*.12,base-s*.34).lineTo(x+s*.34,base-s*.08).lineTo(x+s*.74,base-s*.66).stroke().restore()}
  /* atoms: words made of pieces that stay together */
  function atoms(l,s){
    var words=[],cur=[];
    function end(){if(cur.length){words.push({a:cur});cur=[]}}
    function text(t,o){var bits=t.split(/( +)/);bits.forEach(function(x){
      if(!x)return;if(/^ +$/.test(x)){end();words.push({sp:x.length});return}
      (x.match(/[^\/]*\/|[^\/]+/g)||[]).forEach(function(y2,i,arr){var a={t:y2,b:o.b,u:o.u,w:wid(y2,o.b,s),strike:o.strike,val:o.val};cur.push(a);if(i<arr.length-1&&!o.keep){end();words.push({z:1})}})})}
    l.p.forEach(function(a){
      if(a.choice){var pick=a.id?values[a.id]:null;a.choice.forEach(function(c,i){text(c,{b:l.b,u:l.u||a.u,strike:pick!=null&&pick!==""&&+pick!==i});if(i<a.choice.length-1)text("/",{b:l.b,u:l.u||a.u})});return}
      if("box" in a){cur.push({sq:1,on:a.box&&values[a.box],w:s*1.15});return}
      if(a.opt){if(values[a.opt])cur.push({tick:1,w:s*1.05});text(a.t,{b:l.b,u:l.u});return}
      if(a.cells){cur.push({cells:a.cells,v:String(values[a.key]||"").replace(/[^0-9०-९]/g,""),w:a.cells*s*1.12});return}
      if("w" in a&&("hand" in a)){
        var v=a.hand||a.dead?"":G.val(values,a);v=String(v).trim();
        if(a.bx){cur.push({bx:1,v:v,w:Math.max(a.w*s*.52,wid(v,false,s)+s*.5)});return}
        if(v){var vw=wid(v,l.b,s),need=a.w*s*.52;
          if(!a.fill)cur.push({gap:Math.max((need-vw)/2,s*.22),open:a.open||need<=vw});
          if(a.fill)cur.push({gap:s*.22,open:true});
          text(v,{b:l.b,val:!a.open});
          if(!a.fill)cur.push({gap:Math.max((need-vw)/2,s*.12),open:a.open||need<=vw})}
        else if(a.fill){if(!a.open)cur.push({gap:0,fill:1})}
        else cur.push({gap:a.w*s*.52,open:a.open});
        return}
      text(a.t,{b:l.b||a.b,u:l.u||a.u})});
    end();return words}
  function lay(l,width,s){
    var ws=atoms(l,s),lines=[],sp=wid(" ",l.b,s)*1.15,cur=[],cw=0,first=(l.first||0)*s,avail=width-first;
    function push(last){while(cur.length&&(cur[cur.length-1].sp||cur[cur.length-1].z)){if(cur[cur.length-1].sp)cw-=cur[cur.length-1].sp*sp;cur.pop()}
      lines.push({w:cur,cw:cw,last:last,x:lines.length?0:first,avail:avail});cur=[];cw=0;avail=width}
    function ww(a){return a.reduce(function(n,p){return n+("gap" in p?p.gap:p.w)},0)}
    ws.forEach(function(w){
      if(w.sp){if(cur.length){cur.push(w);cw+=w.sp*sp}return}
      if(w.z){cur.push(w);return}
      var n=ww(w.a);
      while(cw+n>avail+.5){
        var room=avail-cw,g=w.a[0];
        if(g&&"gap" in g&&!g.fill&&g.gap>s*3&&room>s*2.5&&g.gap>room+s){cur.push({a:[{gap:room,open:g.open}]});cw+=room;g.gap-=room;n-=room;push(false);continue}
        if(cur.length){push(false);continue}
        if(w.a.length>1){var k=1,t=("gap" in w.a[0]?w.a[0].gap:w.a[0].w);while(k<w.a.length&&t+("gap" in w.a[k]?w.a[k].gap:w.a[k].w)<=avail){t+=("gap" in w.a[k]?w.a[k].gap:w.a[k].w);k++}
          cur.push({a:w.a.slice(0,k)});cw+=t;w={a:w.a.slice(k)};n=ww(w.a);push(false);if(!w.a.length)return;continue}
        if(g.t&&g.w>avail){var c=Array.from(new Intl.Segmenter("ne",{granularity:"grapheme"}).segment(g.t),function(z){return z.segment}),q=c.length;while(q>1&&wid(c.slice(0,q).join(""),g.b,s)>avail)q--;
          var h1=c.slice(0,q).join(""),h2=c.slice(q).join("");cur.push({a:[Object.assign({},g,{t:h1,w:wid(h1,g.b,s)})]});push(false);if(!h2)return;w={a:[Object.assign({},g,{t:h2,w:wid(h2,g.b,s)})]};n=ww(w.a);continue}
        if("gap" in g&&g.gap>avail){g.gap=avail;n=avail}
        break}
      if(w.a.length){cur.push(w);cw+=n}});
    if(cur.length||!lines.length)push(true);
    return{lines:lines,sp:sp,h:lines.length*s*LH}}
  function draw(l,L,x,yy,width,s){
    L.lines.forEach(function(ln,i){
      var base=yy+i*s*LH+s*1.14,nsp=ln.w.reduce(function(n,w){return n+(w.sp||0)},0),free=ln.avail-ln.cw,sp=L.sp,px=x+ln.x,uS=null;
      var fills=0;ln.w.forEach(function(w){(w.a||[]).forEach(function(p){if(p.fill)fills++})});
      if(fills){ln.w.forEach(function(w){(w.a||[]).forEach(function(p){if(p.fill)p.gap=free/fills})})}
      else if(l.al==="j"&&!ln.last&&nsp){var gs=0;ln.w.forEach(function(w){(w.a||[]).forEach(function(p){if("gap" in p&&!p.open)gs++})});if(gs&&free>nsp*1.5){sp+=1.5;var more=(free-nsp*1.5)/gs;ln.w.forEach(function(w){(w.a||[]).forEach(function(p){if("gap" in p&&!p.open)p.gap+=more})})}else sp+=free/nsp}else if(l.al==="r")px+=free;else if(l.al==="c")px+=free/2;
      function uEnd(to){if(uS!=null){rule(uS,base+s*.22,to,.8);uS=null}}
      ln.w.forEach(function(w,wi){
        if(w.z)return;
        if(w.sp){var nx=ln.w[wi+1];if(uS!=null&&!(nx&&nx.a&&nx.a[0].u||nx&&nx.z))uEnd(px);px+=w.sp*sp;return}
        w.a.forEach(function(p){
          if(!p.u)uEnd(px);
          if("gap" in p){if(!p.open)dots(px,base+1,p.gap,s);px+=p.gap;return}
          if(p.t!=null){if(p.u&&uS==null)uS=px;put(p.t,px,base,p.b,s);if(p.val)dots(px,base+s*.3,p.w,s);if(p.strike)rule(px-.5,base-s*.3,px+p.w+.5,1);px+=p.w;return}
          if(p.sq){doc.lineWidth(.9).strokeColor("#000").rect(px+s*.1,base-s*.72,s*.86,s*.86).stroke();if(p.on)tick(px+s*.12,base,s);px+=p.w;return}
          if(p.tick){tick(px,base,s);px+=p.w;return}
          if(p.bx){doc.lineWidth(.8).strokeColor("#000").rect(px,base-s*.98,p.w,s*1.32).stroke();if(p.v)put(p.v,px+(p.w-wid(p.v,false,s))/2,base,false,s);px+=p.w;return}
          if(p.cells){var c=s*1.12;for(var j=0;j<p.cells;j++){doc.lineWidth(.8).strokeColor("#000").rect(px+j*c,base-s*.92,c,s*1.2).stroke();var d=p.v[j];if(d){d=G.nep(d);put(d,px+j*c+(c-wid(d,false,s))/2,base,false,s)}}px+=p.w}})});
      uEnd(px)})}
  var PAD=5;
  function size(b,width,s){ /* height of a block, with its layout kept */
    if("gap" in b&&!b.p)return{h:b.gap*s};
    if(b.rule)return{h:s*.7};
    if(b.bar)return{h:s*1.75};
    if(b.p){var ss=b.small?s*.86:s,ind=b.ind*s,hang=b.hang?b.hang*s:0,L=lay(b,width-ind-hang,ss);return{h:L.h,L:L,ss:ss,ind:ind,hang:hang}}
    if(b.office)return stack(b.office,width,s);
    if(b.box){var c=stack(b.box,width-2*PAD-4,s);return{h:Math.max(c.h+2*PAD,(b.h||0)*s),c:c}}
    if(b.cols){var tot=b.cols.reduce(function(n,c){return n+c[0]},0),cs=b.cols.map(function(c){var w=width*c[0]/tot;return{w:w,c:stack(c[1],w-6,s)}});return{h:Math.max.apply(null,cs.map(function(c){return c.c.h})),cs:cs}}
    if(b.table){var T=b.table,sum=T.w.reduce(function(n,v){return n+v},0),ws=T.w.map(function(v){return T.abs||sum<40?v*s*.78:width*v/sum});
      var g=G.grid(T.rows),rows=T.rows.map(function(r,i){var cs=r.map(function(c,k){var j=g[i].at[k],w=0,n;for(n=0;n<c.cs;n++)w+=ws[j+n];var q=stack(c,w-2*PAD,s);q.w=w;q.j=j;q.rs=c.rs;return q});
        return{cs:cs,h:Math.max.apply(null,[(T.h&&T.h[i]||0)*s,s*1.5].concat(cs.map(function(c){return c.rs>1?0:c.h+6})))}});
      rows.forEach(function(r,i){r.cs.forEach(function(c){if(c.rs>1){var have=0,n;for(n=0;n<c.rs;n++)have+=rows[i+n].h;if(have<c.h+6)rows[i+c.rs-1].h+=c.h+6-have}})});
      return{ws:ws,rows:rows,h:rows.reduce(function(n,r){return n+r.h},0)}}
    return{h:0}}
  function stack(list,width,s){var it=list.map(function(b){return{b:b,z:size(b,width,s)}});return{it:it,h:it.reduce(function(n,i){return n+i.z.h},0)}}
  function paint(b,z,x,yy,width,s){
    if(b.p){if(b.num)put(b.num,x+z.ind,yy+z.ss*1.14,b.b,z.ss);draw(b,z.L,x+z.ind+z.hang,yy,width-z.ind-z.hang,z.ss);return}
    if(b.rule){rule(x,yy+s*.35,x+width);return}
    if(b.bar){doc.rect(x,yy,width,s*1.55).fill("#000");F(true,s);doc.fillColor("#fff").text(b.bar,b.l?x+PAD:x+(width-doc.widthOfString(b.bar))/2,yy+s*1.1-s*1.13,{lineBreak:false});return}
    if(b.office)return pstack(z,x,yy,width,s);
    if(b.box){doc.lineWidth(.9).strokeColor("#000").rect(x,yy,width,z.h).stroke();return pstack(z.c,x+PAD+2,yy+PAD-1,width-2*PAD-4,s)}
    if(b.cols){var cx=x;z.cs.forEach(function(c){pstack(c.c,cx,yy,c.w-6,s);cx+=c.w});return}
    if(b.table){var ty=yy;z.rows.forEach(function(r,i){r.cs.forEach(function(c){var tx=x,hh=0,n;for(n=0;n<c.j;n++)tx+=z.ws[n];for(n=0;n<c.rs;n++)hh+=z.rows[i+n].h;doc.lineWidth(.8).strokeColor("#000").rect(tx,ty,c.w,hh).stroke();pstack(c,tx+PAD,ty+2,c.w-2*PAD,s)});ty+=r.h})}}
  function pstack(c,x,yy,width,s){c.it.forEach(function(i){paint(i.b,i.z,x,yy,width,s);yy+=i.z.h})}
  function brk(){doc.addPage(PG);pages++;y=MT}
  function flow(list){list.forEach(function(b,i){
    if(b.page){if(y>MT)brk();return}
    if(b.office)return flow(b.office);
    var w=W-2*MX,z=size(b,w,fs),need=z.h;
    /* a heading line stays with the table under it */
    if(b.p&&z.L.h<fs*LH*2.2){var j=i+1;while(list[j]&&"gap" in list[j]&&!list[j].p)need+=list[j++].gap*fs;if(list[j]&&list[j].table)need+=size(list[j],w,fs).h;else need=z.h}
    if(y+need>H-MB&&y>MT){if("gap" in b&&!b.p)return;brk()}
    paint(b,z,MX,y,w,fs);y+=z.h})}
  flow(P.body);
  doc.end();return pages}
root.GTNFormsPDF=build;
})(typeof window!=="undefined"?window:globalThis);
