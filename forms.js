/* GovTech Nepal forms: the part shared by the page, the PDF and the Word file.
   Reads the small markup in data/forms.json. Holds what is typed in memory only: nothing is sent or stored. */
(function(root){
"use strict";
var ND="०१२३४५६७८९";
function nep(s){return String(s).replace(/[0-9]/g,function(d){return ND[+d]})}
/* a line is "flags: text"; flags: l c r j, b bold, u underline, i first line indent, h hanging number, s small, >n indent in em */
function line(s){
  if(typeof s==="number")return{gap:s};
  var m=/^([a-z]+)([\d.]*)(?:>([\d.]+))?: ?/.exec(s);
  if(!m){if(s==="---")return{page:1};return{p:inline(s),al:"l",ind:0}}
  var f=m[1],o={al:/r/.test(f)?"r":/c/.test(f)?"c":/j/.test(f)?"j":"l",b:/b/.test(f),u:/u/.test(f),first:/i/.test(f)?2.2:0,small:/s/.test(f),ind:m[3]?+m[3]:0};
  var t=s.slice(m[0].length);
  if(/h/.test(f)){o.hang=m[2]?+m[2]:1.8;var k=t.indexOf(" ");o.num=t.slice(0,k);t=t.slice(k+1);if(o.num.length>3&&!m[2])o.hang=2.4}
  o.p=inline(t);return o}
/* inline: [key|width|flags|hint] blank, the hint shows faintly on screen only, [~|w] by hand, flag x draws the blank as a box, [#key|n] boxes, [x|key] tick box, [o|key|text] option, {a/b} strike what does not apply, __underline__, **bold** */
function inline(t){
  var out=[],re=/\[(#?[a-z~][a-z0-9]*)\|([^\]|]*)(?:\|([^\]|]*))?(?:\|([^\]]*))?\]|\{([^}]+)\}|(\*\*|__)/g,m,i=0,b=false,u=false,ch=0;
  function txt(s){if(s)out.push({t:s,b:b,u:u})}
  while((m=re.exec(t))){
    txt(t.slice(i,m.index));i=re.lastIndex;
    if(m[6]){if(m[6]==="**")b=!b;else u=!u;continue}
    if(m[5]){out.push({choice:m[5].split("/"),raw:m[5],u:u});continue}
    var k=m[1];
    if(k==="x")out.push({box:m[2]});
    else if(k==="o")out.push({opt:m[2],t:m[3]});
    else if(k[0]==="#")out.push({cells:+m[2],key:k==="#~"?"":k.slice(1)});
    else{var f=m[3]||"";out.push({key:k==="~"?"":k,hand:k==="~",w:m[2]==="*"?0:+m[2],fill:m[2]==="*",open:/o/.test(f),num:/n/.test(f),en:/e/i.test(f),caps:/E/.test(f),bx:/x/.test(f),hint:m[4]||""})}
  }
  txt(t.slice(i));return out}
function walk(list,fn,office){list.forEach(function(b){
  if(typeof b==="string"||typeof b==="number"){fn(line(b),office);return}
  if(b.office)return walk(b.office,fn,true);
  if(b.bar)return;
  if(b.box)return walk(b.box,fn,office);
  if(b.cols)return b.cols.forEach(function(c){walk(c[1],fn,office)});
  if(b.table)b.table.rows.forEach(function(r){r.forEach(function(c){walk(typeof c==="string"?[c]:c.c||c,fn,office)})})})}
/* a table cell may be {c:[lines],cs:columns,rs:rows}; grid() gives each cell its first column */
function grid(rows){var full=[];return rows.map(function(r,i){var j=0;full[i]=full[i]||[];return r.map(function(c){while(full[i][j])j++;var at=j,a,b;for(a=0;a<(c.rs||1);a++){full[i+a]=full[i+a]||[];for(b=0;b<(c.cs||1);b++)full[i+a][at+b]={c:c,first:a===0,lead:b===0}}j+=c.cs||1;return at})}).map(function(at,i){return{at:at,full:full[i]}})}
/* choice keys are given in reading order, so the page, PDF and Word agree */
function prepare(form){
  if(form._p)return form._p;
  var n=0,keys=[],seen={};
  function conv(list,office){return list.map(function(b){
    if(typeof b==="string"||typeof b==="number"){var l=line(b);l.off=office;(l.p||[]).forEach(function(a){
      if(a.choice){a.id=office?"":"~c"+(++n);if(a.id)keys.push(a.id)}
      if(office){a.dead=true}
      var k=a.key||a.box||a.opt;if(k&&!office&&!seen[k]){seen[k]=1;keys.push(k)}});return l}
    if(b.office)return{office:conv(b.office,true)};
    if(b.box)return{box:conv(b.box,office),h:b.h,al:b.al};
    if(b.cols)return{cols:b.cols.map(function(c){return[c[0],conv(c[1],office)]})};
    if(b.table)return{table:{w:b.table.w,abs:b.table.abs,h:b.table.h,rows:b.table.rows.map(function(r){return r.map(function(c){var x=conv(typeof c==="string"?(c?[c]:[]):c.c||c,office);x.cs=c.cs||1;x.rs=c.rs||1;return x})})}};
    return b})}
  form._p={body:conv(form.body,false),keys:keys};return form._p}
function val(v,a){var s=v[a.key];return s==null?"":s}
root.GTNForms={line:line,inline:inline,walk:walk,grid:grid,prepare:prepare,val:val,nep:nep};
})(typeof window!=="undefined"?window:globalThis);

/* Word file (.docx) of a form, written in the browser as plain OOXML in an uncompressed zip. */
(function(root){
"use strict";
var G=root.GTNForms,FONT="Nirmala UI";
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,"")}
function build(form,values){
  var P=G.prepare(form),fs=form.size||12,LH=form.lhw||form.lh||1.62,LAND=!!form.land,FULL=LAND?14598:9426;
  function run(t,o){o=o||{};var s=Math.round((o.s||fs)*2);
    return '<w:r><w:rPr><w:rFonts w:ascii="'+FONT+'" w:hAnsi="'+FONT+'" w:cs="'+FONT+'" w:eastAsia="'+FONT+'"/>'+(o.b?"<w:b/><w:bCs/>":"")+(o.strike?"<w:strike/>":"")+(o.white?'<w:color w:val="FFFFFF"/>':"")+'<w:sz w:val="'+s+'"/><w:szCs w:val="'+s+'"/>'+(o.u?'<w:u w:val="'+o.u+'"/>':"")+(o.box?'<w:bdr w:val="single" w:sz="6" w:space="0" w:color="000000"/>':"")+'<w:lang w:val="en-US" w:bidi="ne-NP"/></w:rPr>'+(t==="\t"?"<w:tab/>":'<w:t xml:space="preserve">'+esc(t)+"</w:t>")+"</w:r>"}
  function para(inner,o){o=o||{};var h=Math.round((o.h||(o.s||fs)*LH)*20);
    return '<w:p><w:pPr>'+(o.pb?"<w:pageBreakBefore/>":"")+(o.rule?'<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="000000"/></w:pBdr>':"")+(o.black?'<w:shd w:val="clear" w:color="auto" w:fill="000000"/>':"")+(o.tab?'<w:tabs><w:tab w:val="left" w:pos="'+o.tab+'"/></w:tabs>':"")+'<w:spacing w:before="0" w:after="0" w:line="'+h+'" w:lineRule="exact"/>'+(o.left||o.hang||o.first?'<w:ind w:left="'+(o.left||0)+'"'+(o.hang?' w:hanging="'+o.hang+'"':"")+(o.first?' w:firstLine="'+o.first+'"':"")+"/>":"")+(o.jc?'<w:jc w:val="'+o.jc+'"/>':"")+"</w:pPr>"+inner+"</w:p>"}
  /* how many dots are left on a line of a narrow cell, so that it does not wrap */
  function room(l,w,s){var n=0;l.p.forEach(function(a){if(a.t)n+=a.t.replace(/[\u0900-\u0903\u093a-\u094f]/g,"").length});return Math.max(5,(w/20-n*s*.6)/(s*.27)*.86)}
  var brk=false;
  function linep(l,w){
    if(l.gap!=null&&!l.p)return para("",{h:Math.max(1,l.gap*fs)});
    var s=l.small?fs*.86:fs,o={s:s,b:l.b},r="",em=s*20;
    function put(t,x){r+=run(t,Object.assign({s:s,b:l.b,u:l.u?"single":""},x||{}))}
    if(l.num){put(l.num);r+=run("\t",{s:s})}
    var pv="";l.p.forEach(function(a){var pp=pv;pv=a.t||"";
      if(a.choice){var pk=a.id?values[a.id]:null;a.choice.forEach(function(c,i){put(c,{strike:pk!=null&&pk!==""&&+pk!==i});if(i<a.choice.length-1)put("/")});return}
      if("box" in a){put(a.box&&values[a.box]?"\u2612":"\u2610");return}
      if(a.opt){if(values[a.opt])put("\u2713 ");put(a.t);return}
      if(a.bx){var bv=a.hand||a.dead?"":String(G.val(values,a)).trim(),bn=Math.max(1,Math.round((a.w-bv.length)/2));put(new Array(bn+1).join("\u2002")+bv+new Array(bn+1).join("\u2002"),{box:1});put("\u2009");return}
      if(a.cells){var d=G.nep(String(values[a.key]||"").replace(/[^0-9०-९]/g,"")),t="";for(var i=0;i<a.cells;i++)t+=(i?"\u2502":"")+"\u202f"+(d[i]||"\u2007")+"\u202f";put(t,{box:1});return}
      if("hand" in a){var v=a.hand||a.dead?"":String(G.val(values,a)).trim();
        if(v)put((/\S$/.test(pp)?"\u2009":"")+v,{u:a.open?(l.u?"single":""):"dotted"});
        else if(!a.open)put(new Array(Math.round(a.fill&&LAND&&w?room(l,w,s):(a.fill?20:a.w)*2.1)+1).join("."),{u:""});else if(!a.fill&&a.w&&a!==l.p[l.p.length-1])put(new Array(Math.round(a.w*1.8)+1).join("\u00a0"),{u:""});return}
      put(a.t,{b:l.b||a.b,u:l.u||a.u?"single":""})});
    var ind=Math.round(l.ind*em),hang=l.hang?Math.round(l.hang*em):0;
    return para(r,{s:s,jc:{r:"right",c:"center",j:"both"}[l.al]||"",left:ind+hang,hang:hang,tab:hang?ind+hang:0,first:l.first?Math.round(l.first*em):0})}
  var NOB='<w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>',
      BOR='<w:tblBorders>'+["top","left","bottom","right","insideH","insideV"].map(function(k){return'<w:'+k+' w:val="single" w:sz="6" w:space="0" w:color="000000"/>'}).join("")+"</w:tblBorders>";
  function tbl(ws,rows,border,hs,pad){
    return '<w:tbl><w:tblPr><w:tblW w:w="'+ws.reduce(function(a,b){return a+b},0)+'" w:type="dxa"/>'+(border?BOR:NOB)+'<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="'+pad+'" w:type="dxa"/><w:right w:w="'+pad+'" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'+ws.map(function(w){return'<w:gridCol w:w="'+w+'"/>'}).join("")+"</w:tblGrid>"+
    rows.map(function(r,i){return"<w:tr>"+'<w:trPr><w:cantSplit/>'+(hs&&hs[i]?'<w:trHeight w:val="'+Math.round(hs[i]*fs*20)+'" w:hRule="atLeast"/>':"")+"</w:trPr>"+r.map(function(c,j){var x=c&&c.x!=null?c:{x:c,w:ws[j]};return'<w:tc><w:tcPr><w:tcW w:w="'+x.w+'" w:type="dxa"/>'+(x.cs>1?'<w:gridSpan w:val="'+x.cs+'"/>':"")+(x.vm?'<w:vMerge'+(x.vm===2?' w:val="restart"':"")+"/>":"")+"</w:tcPr>"+(x.x||para("",{h:fs}))+"</w:tc>"}).join("")+"</w:tr>"}).join("")+"</w:tbl>"}
  var TINY=para("",{h:1});
  function many(list,w){var o="";list.forEach(function(b,i){var x=block(b,w),j=i+1;
    /* a heading line stays with the table under it */
    if(b.p||("gap" in b)){while(list[j]&&"gap" in list[j]&&!list[j].p)j++;if(list[j]&&list[j].table&&(b.p?j>i:true))x=x.replace("<w:pPr>","<w:pPr><w:keepNext/>")}
    o+=x});return o}
  function cell(list,w){var o=many(list,w);return/<\/w:tbl>$/.test(o)?o+TINY:o}
  function block(b,w){
    if(b.page){brk=true;return para("",{h:1,pb:1})}
    if(b.rule)return para("",{h:fs*.6,rule:1});
    if(b.bar)return para(run(b.bar,{b:1,white:1}),{black:1,jc:b.l?"":"center",h:fs*1.6})+para("",{h:fs*.2});
    if(b.office)return many(b.office,w);
    if(b.p||b.gap!=null)return linep(b,w);
    if(b.box)return tbl([w-40],[[cell(b.box,w-240)]],true,[b.h||0],100)+TINY;
    if(b.cols){var tot=b.cols.reduce(function(n,c){return n+c[0]},0),ws=b.cols.map(function(c){return Math.floor(w*c[0]/tot)});return tbl(ws,[b.cols.map(function(c,i){return cell(c[1],ws[i]-60)})],false,null,0)+TINY}
    if(b.table){var T=b.table,sum=T.w.reduce(function(n,v){return n+v},0),abs=T.abs||sum<40,W2=T.w.map(function(v){return Math.floor(abs?v*fs*.78*20:w*v/sum)});
      return tbl(W2,G.grid(T.rows).map(function(g){var out=[];g.full.forEach(function(q,j){if(!q.lead)return;var c=q.c,w=0,n;for(n=0;n<(c.cs||1);n++)w+=W2[j+n];out.push({x:q.first?cell(c,w-200):"",w:w,cs:c.cs||1,vm:c.rs>1?(q.first?2:1):0})});return out}),true,T.h,100)+TINY}
    return""}
  var body=many(P.body,FULL);
  var doc='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+body+'<w:sectPr>'+(LAND?'<w:pgSz w:w="16838" w:h="11906" w:orient="landscape"/><w:pgMar w:top="960" w:right="1120" w:bottom="640" w:left="1120" w:header="0"':'<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="960" w:right="1240" w:bottom="840" w:left="1240" w:header="0"')+' w:footer="0" w:gutter="0"/></w:sectPr></w:body></w:document>';
  return zip({"[Content_Types].xml":'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>',
    "_rels/.rels":'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
    "word/document.xml":doc})}
function crc(b){var c,n,k;if(!crc.t){crc.t=[];for(n=0;n<256;n++){c=n;for(k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;crc.t[n]=c>>>0}}c=0xFFFFFFFF;for(n=0;n<b.length;n++)c=crc.t[(c^b[n])&255]^(c>>>8);return(c^0xFFFFFFFF)>>>0}
function zip(files){var enc=new TextEncoder(),parts=[],dir=[],off=0;
  function u(n,l){var a=[];while(l--){a.push(n&255);n=Math.floor(n/256)}return a}
  Object.keys(files).forEach(function(name){var nb=enc.encode(name),d=enc.encode(files[name]),c=crc(d),h=[].concat(u(20,2),u(0x0800,2),u(0,2),u(0,2),u(0x5C21,2),u(c,4),u(d.length,4),u(d.length,4),u(nb.length,2),u(0,2));
    var a=new Uint8Array([].concat(u(0x04034b50,4),h));parts.push(a,nb,d);dir.push([new Uint8Array([].concat(u(0x02014b50,4),u(20,2),h,u(0,2),u(0,2),u(0,2),u(0,4),u(off,4))),nb]);off+=a.length+nb.length+d.length});
  var st=off,n=dir.length;dir.forEach(function(d){parts.push(d[0],d[1]);off+=d[0].length+d[1].length});
  parts.push(new Uint8Array([].concat(u(0x06054b50,4),u(0,2),u(0,2),u(n,2),u(n,2),u(off-st,4),u(st,4),u(0,2))));
  var tot=parts.reduce(function(s,p){return s+p.length},0),out=new Uint8Array(tot),i=0;parts.forEach(function(p){out.set(p,i);i+=p.length});return out}
root.GTNFormsDocx=build;
})(typeof window!=="undefined"?window:globalThis);

/* GovTech Nepal forms: the list, the fill view and the Print, PDF and Word buttons.
   What someone types is kept in this page's memory only. There is no storage and no request that carries it. */
(function(){
"use strict";
var G=window.GTNForms,D=window.GTNFormsData,root=document.querySelector("[data-forms]");
if(!G||!D||!root)return;
var NE=root.getAttribute("data-lang")!=="en",BASE=root.getAttribute("data-assets"),VER=root.getAttribute("data-v")||"";
var S=NE?{print:"छाप्नुहोस्",pdf:"PDF",word:"Word",clear:"खाली गर्ने",sure:"साँच्चै मेट्ने?",close:"बन्द",wait:"तयार हुँदै",fail:"PDF बनेन। छाप्नुहोस् थिचेर \"Save as PDF\" रोज्नुहोस्।",
 safe:"यहाँ लेखेको कुरा तपाईंकै यन्त्रमा रहन्छ। कतै पठाइँदैन, राखिँदैन र पृष्ठ बन्द गरेपछि मेटिन्छ।",
 off:"कार्यालयले भर्ने भाग",src:"आधिकारिक स्रोत",law:"कानून",clause:"ढाँचा",ver:"संस्करण",read:"पढिएको मिति",where:"बुझाउने ठाउँ",page:"आधिकारिक पृष्ठ हेर्नुहोस्",file:"आधिकारिक फाइल",pg:"पृष्ठ",
 pick:"ठाउँ छोएर लेख्नुहोस्। \"/\" ले छुट्याइएका शब्दमा आफूलाई मिल्ने छुनुहोस्, बाँकी काटिन्छन्। सही र औंठाछाप छापेपछि गर्नुहोस्।",
 pick2:"ठाउँ छोएर लेख्नुहोस्। सही छापेपछि गर्नुहोस्।",
 disc:"गभटेक नेपाल सरकारी कार्यालय होइन। शब्द र क्रम आधिकारिक ढाँचाकै हुन्, अक्षरको रूप र पृष्ठ टुट्ने ठाउँ फरक हुन सक्छ।",blank:"लेख्ने ठाउँ",one:"फाराम",none:"मिलेन। अर्को शब्द वा कार्यालय छान्नुहोस्।"}:
 {print:"Print",pdf:"PDF",word:"Word",clear:"Clear",sure:"Clear it all?",close:"Close",wait:"Preparing",fail:"The PDF could not be made. Press Print and choose \"Save as PDF\".",
 safe:"What you type stays on this device. It is not sent or stored, and is gone when you close the page.",
 off:"The office fills this part",src:"Official source",law:"Law",clause:"Format",ver:"Version",read:"Read on",where:"Goes to",page:"See the official page",file:"Official file",pg:"page",
 pick:"Tap a space and type. Where words are split by \"/\", tap the one that applies and the rest are struck out. Sign and add thumbprints after printing.",
 pick2:"Tap a space and type. Sign after printing.",
 disc:"GovTech Nepal is not a government office. The words and their order are the official format's own; the lettering and page breaks may differ.",blank:"Space to fill",one:"forms",none:"Nothing found. Try another word or office."};
var ONE=root.hasAttribute("data-one");  /* the page of one form: it carries that form only */
var L=NE?"ne":"en",byId={},mem={};D.forms.forEach(function(f){byId[f.id]=f});
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function ic(n){var s=document.createElementNS("http://www.w3.org/2000/svg","svg"),u=document.createElementNS("http://www.w3.org/2000/svg","use");s.setAttribute("class","i");s.setAttribute("aria-hidden","true");s.setAttribute("focusable","false");u.setAttribute("href","#i-"+n);s.appendChild(u);return s}
function num(n){return NE?G.nep(n):String(n)}

/* list: search and office chips */
var q=root.querySelector("[data-forms-q]"),chips=[].slice.call(root.querySelectorAll("[data-office]")),tiles=[].slice.call(root.querySelectorAll("[data-form]")),secs=[].slice.call(root.querySelectorAll("[data-forms-sec]")),line=root.querySelector("[data-forms-n]"),office="",cats=root.querySelector("[data-forms-cats]"),back=root.querySelector("[data-forms-back]"),cat="";  /* cat: the subject that is open; the cards show while nothing is chosen or typed */
function norm(s){return s.toLowerCase().normalize("NFC").replace(/[\u200c\u200d]/g,"").replace(/[ीि]/g,"ि").replace(/[ूु]/g,"ु").replace(/[शष]/g,"स").replace(/व/g,"ब").replace(/[.,'"()\/]/g," ")}
function list(){var w=q?norm(q.value).split(/\s+/).filter(Boolean):[],n=0;
  if(cat&&(office||w.length)){cat="";history.replaceState(null,"",base())}var home=cats&&!office&&!w.length&&!cat;
  tiles.forEach(function(t){if(!t._s)t._s=norm(t.getAttribute("data-s")||"");
    var ok=(!office||(" "+t.getAttribute("data-offices")+" ").indexOf(" "+office+" ")>-1)&&w.every(function(x){return t._s.indexOf(x)>-1})&&(!cat||t.closest("[data-forms-sec]").getAttribute("data-forms-sec")===cat);t.hidden=!ok;if(ok&&t.getAttribute("data-form")!=="online")n++});
  if(office&&w.length&&!tiles.some(function(t){return!t.hidden})){office="";chips.forEach(function(d){d.setAttribute("aria-pressed",String(!d.getAttribute("data-office")))});return list()}
  if(cats){cats.hidden=!home;back.hidden=!cat;root.classList.add("fm-on")}
  secs.forEach(function(s){s.hidden=home||![].some.call(s.querySelectorAll("[data-form]"),function(t){return!t.hidden})});
  if(line)line.textContent=tiles.some(function(t){return!t.hidden})?num(n)+" "+S.one:S.none}
if(q)q.addEventListener("input",list);
function base(){return CL?FB:location.pathname}
function subject(){var m=/[?&]subject=([a-z-]+)/.exec(location.search),c=m&&cats&&cats.querySelector('[data-subject="'+m[1]+'"]')?m[1]:"";if(c===cat)return;cat=c;if(c){office="";if(q)q.value="";chips.forEach(function(d){d.setAttribute("aria-pressed",String(!d.getAttribute("data-office")))})}list()}
function go(e,u){if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();var was=cat;history.pushState({fc:1},"",u);subject();
  var t=cat?root.querySelector('[data-forms-sec="'+cat+'"] .fm-h'):cats.querySelector('[data-subject="'+was+'"]');if(cat){t.tabIndex=-1;t.focus({preventScroll:true});var y=back.getBoundingClientRect().top-90;if(y<0||y>innerHeight*.6)window.scrollBy(0,y)}else if(t)t.focus()}
if(cats){cats.addEventListener("click",function(e){var a=e.target.closest("[data-subject]");if(a)go(e,base()+"?subject="+a.getAttribute("data-subject"))});back.firstChild.addEventListener("click",function(e){go(e,base())})}
chips.forEach(function(c){c.addEventListener("click",function(){office=c.getAttribute("data-office");chips.forEach(function(d){d.setAttribute("aria-pressed",String(d===c))});list()})});

/* the live site's clean addresses: forms/<id> for a form, forms?office=<id> for an office */
var CL=(window.GTN||{}).cl||null,FB=CL?CL.b+"forms":"",LT=CL&&CL.t||document.title;
function at(id){return CL?FB+"/"+id:"#f="+id}
/* fill view */
var view=null,cur=null,vals=null,last=null,hush=false;
window.GTN_typed=function(){return Object.keys(mem).some(function(i){var m=mem[i];return Object.keys(m).some(function(k){return m[k]!==""&&m[k]!=null&&m[k]!==0})})};  /* home.js asks before it loads a newer version */
function dirty(){return Object.keys(vals).some(function(k){return vals[k]!==""&&vals[k]!=null&&vals[k]!==0})}
function slash(p,t){(t.match(/[^\/]*\/|[^\/]+/g)||[]).forEach(function(x,i){if(i)p.appendChild(document.createElement("wbr"));p.appendChild(document.createTextNode(x))})}
function fit(b){b.classList.remove("long");if(b.textContent&&b.getBoundingClientRect().width>parseFloat(getComputedStyle(b).minWidth)+1)b.classList.add("long")}
function caret(b,n){var r=document.createRange(),s=getSelection(),t=b.firstChild;if(!t)return;r.setStart(t,Math.min(n,t.length));r.collapse(true);s.removeAllRanges();s.addRange(r)}
function clean(a,t){t=t.replace(/[\r\n]+/g," ");if(a.num)t=G.nep(t);if(a.caps)t=t.toUpperCase();return t}
function next(e){var all=[].slice.call(view.querySelectorAll("[data-k],.ff-cells input")),i=all.indexOf(e);if(all[i+1])all[i+1].focus();else e.blur()}
function blank(a,label){
  var b=el("span","ff-b"+(a.bx?" bx":a.open?" open":"")+(a.fill?" fill":""));b.setAttribute("contenteditable","true");b.setAttribute("role","textbox");b.setAttribute("tabindex","0");b.spellcheck=false;
  b.setAttribute("data-k",a.key);b.setAttribute("aria-label",label||S.blank);b.setAttribute("autocapitalize",a.caps?"characters":"off");b.setAttribute("enterkeyhint","next");b.lang=a.en?"en":"ne";
  if(!a.fill)b.style.minWidth="max("+(a.w*.52)+"em,var(--bmin,0em))";
  var v=G.val(vals,a);if(v)b.textContent=v;if(a.hint){b.setAttribute("data-hint",a.hint);b.setAttribute("aria-placeholder",a.hint)}
  b.addEventListener("input",function(e){if(e.isComposing)return;take(b,a)});
  b.addEventListener("compositionend",function(){take(b,a)});
  b.addEventListener("paste",function(e){e.preventDefault();var t=clean(a,(e.clipboardData||window.clipboardData).getData("text/plain"));if(!document.execCommand("insertText",false,t)){b.textContent+=t;take(b,a)}});
  b.addEventListener("drop",function(e){e.preventDefault()});
  b.addEventListener("keydown",function(e){if(e.key==="Enter"&&!e.isComposing){e.preventDefault();next(b)}});
  return b}
function take(b,a){
  var t=clean(a,b.textContent),s=getSelection(),off=s.rangeCount?s.focusOffset:0;
  if(!t.trim()){b.textContent="";t=""}
  else if(t!==b.textContent||b.children.length||b.childNodes.length>1){var flat=b.childNodes.length===1&&!b.children.length;b.textContent=t;if(document.activeElement===b)caret(b,flat?off:t.length)}
  vals[a.key]=t;fit(b);
  [].forEach.call(view.querySelectorAll('[data-k="'+a.key+'"]'),function(o){if(o!==b){o.textContent=t;fit(o)}})}
function atom(p,a,l,lab){
  if(a.choice){
    if(!a.id){a.choice.forEach(function(c,i){p.appendChild(document.createTextNode(c+(i<a.choice.length-1?"/":"")));p.appendChild(document.createElement("wbr"))});return}
    var g=el("span","ff-c"),bs=[];g.setAttribute("role","group");
    function show(){var v=vals[a.id];bs.forEach(function(b,i){var on=v!=null&&v!==""&&+v===i;b.setAttribute("aria-pressed",String(on));b.classList.toggle("cut",v!=null&&v!==""&&!on)})}
    a.choice.forEach(function(c,i){var b=el("span","ff-o",c);b.setAttribute("role","button");b.tabIndex=0;
      function hit(){vals[a.id]=vals[a.id]===i?null:i;show()}
      b.addEventListener("click",hit);b.addEventListener("keydown",function(e){if(e.key===" "||e.key==="Enter"){e.preventDefault();hit()}});
      bs.push(b);g.appendChild(b);if(i<a.choice.length-1){g.appendChild(document.createTextNode("/"));g.appendChild(document.createElement("wbr"))}});
    show();p.appendChild(g);return}
  if("box" in a||a.opt){var k=a.box||a.opt,dead=!k||a.dead,x=el("span",a.opt?"ff-t opt":"ff-t");
    if(a.opt){x.textContent=a.t;if(a.t.trim().length<25)x.className+=" ff-one"}if(dead){p.appendChild(x);return}
    x.setAttribute("role","checkbox");x.tabIndex=0;x.setAttribute("aria-label",a.opt?a.t.trim():lab||S.blank);
    var set=function(){x.setAttribute("aria-checked",String(!!vals[k]))},tog=function(){vals[k]=vals[k]?0:1;set()};set();
    x.addEventListener("click",tog);x.addEventListener("keydown",function(e){if(e.key===" "||e.key==="Enter"){e.preventDefault();tog()}});p.appendChild(x);return}
  if(a.cells){var c=el("span","ff-cells"),is=[],inp=document.createElement("input");
    for(var i=0;i<a.cells;i++){var z=el("i");is.push(z);c.appendChild(z)}
    if(!a.dead){inp.maxLength=a.cells;inp.inputMode="numeric";inp.autocomplete="off";inp.setAttribute("aria-label",lab||S.blank);inp.setAttribute("enterkeyhint","next");
      var pt=function(){var v=G.nep(vals[a.key]||"");is.forEach(function(z,i){z.textContent=v[i]||"";z.className=document.activeElement===inp&&i===Math.min(v.length,a.cells-1)?"at":""})};
      inp.value=vals[a.key]||"";inp.addEventListener("input",function(){inp.value=inp.value.replace(/[^0-9०-९]/g,"");vals[a.key]=inp.value;pt()});inp.addEventListener("focus",pt);inp.addEventListener("blur",pt);
      inp.addEventListener("keydown",function(e){if(e.key==="Enter"){e.preventDefault();next(inp)}});c.appendChild(inp);pt()}
    p.appendChild(c);return}
  if("hand" in a){if(a.hand||a.dead||!a.key){var h=el("span","ff-h"+(a.bx?" bx":a.open?" open":""));if(a.fill)h.className+=" fill";else h.style.minWidth=(a.w*.52)+"em";p.appendChild(h)}else p.appendChild(blank(a,lab));return}
  var s=(a.b&&!l.b)?el("b"):(a.u&&!l.u)?el("u"):null;if(s&&a.u&&a.b){var u=el("u");s.appendChild(u);slash(u,a.t);p.appendChild(s);return}
  if(s){slash(s,a.t);p.appendChild(s)}else slash(p,a.t)}
var lastLab="",cellLab="";
function words(t){return t.replace(/[:.,।(){}\-–*ः\u00a0]+/g," ").replace(/ +/g," ").replace(/^[ \/]+$/,"").trim()}
function lineText(l){return words((l.num?l.num+" ":"")+(l.p||[]).map(function(a){return a.t||""}).join(""))}
function lineEl(l,own){
  if(l.gap!=null&&!l.p){var g=el("div","ff-gap");g.style.height=l.gap+"em";return g}
  var p=el("div","ff-l al-"+l.al+(l.b?" b":"")+(l.u?" u":"")+(l.small?" sm":""));
  if(l.ind||l.hang)p.style.paddingLeft=((l.ind||0)+(l.hang||0))+"em";
  if(l.first)p.style.textIndent=l.first+"em";
  if(l.num){var n=el("span","ff-n",l.num);n.style.width=l.hang+"em";n.style.marginLeft=-l.hang+"em";p.appendChild(n)}
  var fill=l.p.some(function(a){return a.fill}),lab="",nth="",was="",part=0;if(fill)p.classList.add("row");
  l.p.forEach(function(a){
    if(a.t&&!a.opt&&!a.choice){var w=words(a.t);if(/[^\s०-९\d]/.test(w))lab=w.split(/\s+/).slice(-4).join(" ");else if(w&&!lab)nth=" "+w}
    if(a.choice&&a.id)lab=(lab.split(" ").slice(-1)[0]+" "+a.choice.join("/")).trim();
    if(a.key){part=lab&&lab===was?part+1:1;was=lab}
    if(fill&&a.t&&!a.opt){var s=el("span","ff-s");atom(s,a,l,lab);p.appendChild(s)}else atom(p,a,l,own||(lab&&part>1?lab+", "+num(part):lab)||cellLab||(lastLab+nth))});
  if(lab)lastLab=lab;pairs(l,p,fill);return p}
/* a line of short labels, each followed by its field: on a phone every pair takes a line of its own */
function pairs(l,p,fill){
  if(fill||l.num||l.al==="c"||l.al==="r"||l.p.some(function(a){return a.choice||a.opt||a.cells||"box" in a||"hand" in a&&(a.hand||a.dead)}))return;
  var ks=l.p.filter(function(a){return a.key}).length,ok=ks>1&&!l.p[l.p.length-1].t,was=1;
  l.p.forEach(function(a){if(a.t!=null){if(!/[^\s\d\u0966-\u096f.,;:()\-\u0964]/.test(a.t)||a.t.trim().length>34)ok=0;was=0}else{if(was)ok=0;was=1}});
  if(!ok)return;
  var w=null;[].slice.call(p.childNodes).forEach(function(n){var f=n.nodeType===1&&n.hasAttribute("data-k");
    if(!w){w=el("span","ff-p");w.appendChild(el("span","ff-pl"));p.insertBefore(w,n)}
    if(f){w.appendChild(n);w=null}else{var c=!w.firstChild.firstChild&&n.nodeType===3&&/^[\s,;]+/.exec(n.data);if(c&&w.previousSibling){w.firstChild.appendChild(el("span","ff-cm",c[0]));n.data=n.data.slice(c[0].length)}w.firstChild.appendChild(n)}});
  p.classList.add("ff-ps")}
function many(list,to){list.forEach(function(b){
  if(b.rule)return to.appendChild(el("div","ff-r"));
  if(b.bar)return to.appendChild(el("div","ff-bk"+(b.l?" l":""),b.bar));
  if(b.office){var o=el("div","ff-off");o.setAttribute("data-t",S.off);many(b.office,o);return to.appendChild(o)}
  if(b.box){var x=el("div","ff-x");if(b.h)x.style.minHeight=b.h+"em";many(b.box,x);return to.appendChild(x)}
  if(b.cols){var c=el("div","ff-cols"),tot=b.cols.reduce(function(n,k){return n+k[0]},0);b.cols.forEach(function(k,ki){var d=el("div",k[1].length?"":"empty");d.style.width=(k[0]/tot*100)+"%";
    var tk=k[1].length&&k[1].every(function(x){return x.gap!=null||x.p&&x.p.length===1&&"box" in x.p[0]}),was=b.cols[ki-1],say=tk&&was?was[1].filter(function(x){return x.p}).map(lineText):[],si=0;
    if(tk){k[1].forEach(function(x){d.appendChild(lineEl(x,x.p&&say[si++]))});d.className="tk";if(c.lastChild)c.lastChild.className="tkp"}else many(k[1],d);
    c.appendChild(d)});
    /* two columns of ticks: on a phone they follow one another in the order of the letters */
    if(c.children.length===2&&b.cols.every(function(k){return k[1].length===b.cols[0][1].length&&k[1].every(function(x){return x.p&&x.p.some(function(a){return a.opt})})})){c.classList.add("zip");
      [].forEach.call(c.children,function(d,i){[].forEach.call(d.children,function(x,j){x.style.order=j*2+i})})}
    return to.appendChild(c)}
  if(b.table){var T=b.table,sum=T.w.reduce(function(n,v){return n+v},0),abs=T.abs||sum<40,t=el("table","ff-tb"+(abs?" abs":"")+(!abs&&T.w.length===1?" solo":!abs&&T.w.length===2?" two":!abs&&T.w.length>6?" wide":"")),cg=el("colgroup"),tb=el("tbody");
    T.w.forEach(function(w){var k=el("col");k.style.width=abs?(w*.78)+"em":(w/sum*100)+"%";cg.appendChild(k)});t.appendChild(cg);if(abs)t.style.width=(sum*.78)+"em";
    /* each cell is read out by its column's heading and its row */
    var bare=function(k){return k.every(function(x){return x.p&&x.p.every(function(a){return a.t!=null&&!a.opt})})},txt=function(k){return k.map(lineText).join(" ").trim()},g=G.grid(T.rows),heads=T.rows[0].every(function(k){return k.length&&bare(k)})?g[0].full.map(function(q){return txt(q.c)}):null;
    T.rows.forEach(function(r,i){var tr=el("tr");if(T.h&&T.h[i])tr.style.height=T.h[i]+"em";r.forEach(function(k){var td=el("td");if(k.cs>1)td.colSpan=k.cs;if(k.rs>1)td.rowSpan=k.rs;if(heads&&i){var c0=g[i].full[0].c,rl=c0.length&&bare(c0)&&c0!==k?txt(c0):num(i);cellLab=(heads[g[i].at[r.indexOf(k)]]+" "+rl).trim()}many(k,td);cellLab="";tr.appendChild(td)});tb.appendChild(tr)});t.appendChild(tb);
    var w=el("div","ff-tw");w.appendChild(t);return to.appendChild(w)}
  to.appendChild(lineEl(b))})}
function hasOffPages(b){return b.office&&b.office.some(function(x){return x.page})}
function sheet(f){
  var P=G.prepare(f),wrap=el("div","ff-sheet"),pages=[[]];lastLab="";
  P.body.forEach(function(b){
    if(b.page)return pages.push([]);
    if(hasOffPages(b)){var part=[];b.office.forEach(function(x){if(x.page){pages[pages.length-1].push({office:part});part=[];pages.push([])}else part.push(x)});if(part.length)pages[pages.length-1].push({office:part});return}
    pages[pages.length-1].push(b)});
  pages.forEach(function(pg){var s=el("section","ff-page"+(f.land?" land":""));s.style.setProperty("--fs",(f.size||12)*4/3+"px");s.style.setProperty("--lh",f.lh||1.62);many(pg,s);wrap.appendChild(s)});
  wrap.setAttribute("translate","no");wrap.lang="ne";return wrap}
function row(dl,k,v){if(!v)return;var d=el("div");d.appendChild(el("dt","",k));d.appendChild(typeof v==="string"?el("dd","",v):v);dl.appendChild(d)}
function link(href,icon,text){var a=el("a","mini");a.href=href;a.target="_blank";a.rel="noopener";a.appendChild(ic(icon));a.appendChild(document.createTextNode(text));return a}
function info(f){
  var c=el("aside","ff-info"),dl=el("dl");c.appendChild(el("h3","",S.src));
  row(dl,S.where,f.offices.map(function(o){return D.offices.filter(function(x){return x.id===o})[0][L]}).join(", "));
  row(dl,S.law,f.law&&f.law[L]);row(dl,S.clause,f.clause&&f.clause[L]);row(dl,S.ver,f.version&&f.version[L]);
  row(dl,S.read,D.read&&D.read[f.read]?D.read[f.read][L]:f.read);c.appendChild(dl);
  if(f.note)c.appendChild(el("p","ff-note",f.note[L]));
  if(f.go){var g=el("p","ff-links"),ga=el("a","mini",f.go.t[L]);ga.href=f.go.u[L];g.appendChild(ga);c.appendChild(g)}
  var a=el("div","ff-links");if(f.official.url.indexOf("/content/")<0)a.appendChild(link(BASE+"forms/official/"+f.id+".pdf","doc",S.page));a.appendChild(link(f.official.url+(f.official.page?"#page="+f.official.page:""),"ext",S.file+(f.official.pages?", "+S.pg+" "+num(f.official.pages):"")));c.appendChild(a);
  c.appendChild(el("p","ff-disc",S.disc));return c}
function save(blob,name){var a=el("a");a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},60000)}
var libs=null;
function js(u){return new Promise(function(ok,no){var s=el("script");s.src=u+(VER?"?v="+VER:"");s.onload=ok;s.onerror=no;document.head.appendChild(s)})}
function font(u){return fetch(u).then(function(r){if(!r.ok)throw 0;return r.arrayBuffer()})}
function pdfLibs(){return libs||(libs=Promise.all([js(BASE+"forms/pdfkit.js"),js(BASE+"forms/forms-pdf.js"),font(BASE+"forms/Mukta-Regular.ttf"),font(BASE+"forms/Mukta-Bold.ttf")]).then(function(r){return{regular:r[2],bold:r[3]}}).catch(function(e){libs=null;throw e}))}
function fileName(f){return "GovTech-Nepal-"+f.id}
function btn(cls,icon,text,fn){var b=el("button","btn sm "+cls);b.type="button";b.appendChild(ic(icon));b.appendChild(el("span","",text));b.setAttribute("aria-label",text);b.addEventListener("click",function(){fn(b)});return b}
function open(id){
  var f=byId[id];if(!f)return;if(view)shut();cur=f;vals=mem[id]=mem[id]||{};last=document.activeElement;
  view=el("div","ffv");view.setAttribute("role","dialog");view.setAttribute("aria-modal","true");view.setAttribute("aria-labelledby","ff-t");
  var bar=el("div","ff-bar"),x=el("button","ff-x0");x.type="button";x.setAttribute("aria-label",S.close);x.appendChild(ic("back"));x.addEventListener("click",function(){leave()});
  var t=el("div","ff-tt"),h=el("h2","",f.title[L]);h.id="ff-t";t.appendChild(h);var alt=el("small","",f.title[NE?"en":"ne"]);alt.lang=NE?"en":"ne";t.appendChild(alt);
  var act=el("div","ff-act"),msg=el("p","ff-msg");msg.setAttribute("role","status");
  act.appendChild(btn("primary","doc",S.print,function(){var o=document.title;document.title=fileName(f);if(document.activeElement)document.activeElement.blur();window.print();setTimeout(function(){document.title=o},500)}));
  act.appendChild(btn("line","download",S.pdf,function(b){var s=b.querySelector("span");s.textContent=S.wait;b.disabled=true;msg.textContent="";
    pdfLibs().then(function(fonts){return new Promise(function(ok){window.GTNFormsPDF(window.PDFDocument,fonts,f,vals,ok)})}).then(function(parts){save(new Blob(parts,{type:"application/pdf"}),fileName(f)+".pdf")}).catch(function(){msg.textContent=S.fail}).then(function(){s.textContent=S.pdf;b.disabled=false})}));
  act.appendChild(btn("line","download",S.word,function(){save(new Blob([window.GTNFormsDocx(f,vals)],{type:"application/vnd.openxmlformats-officedocument.wordprocessingml.document"}),fileName(f)+".docx")}));
  act.appendChild(btn("line clear","close",S.clear,function(b){var s=b.querySelector("span");if(!dirty())return;if(b._a){b._a=0;s.textContent=S.clear;mem[f.id]={};var y=view.scrollTop;hush=true;open(f.id);hush=false;view.scrollTop=y;return}b._a=1;s.textContent=S.sure;setTimeout(function(){if(b._a){b._a=0;s.textContent=S.clear}},4000)}));
  bar.appendChild(x);bar.appendChild(t);bar.appendChild(act);view.appendChild(bar);
  var safe=el("p","ff-safe");safe.appendChild(ic("check"));safe.appendChild(el("span","",S.safe));view.appendChild(safe);view.appendChild(msg);
  var main=el("div","ff-main"+(f.land?" land":"")),left=el("div","ff-left"),P=G.prepare(f);
  left.appendChild(el("p","ff-how",P.keys.some(function(k){return k[0]==="~"})?S.pick:S.pick2));left.appendChild(sheet(f));main.appendChild(left);main.appendChild(info(f));view.appendChild(main);
  var rel=ONE&&document.querySelector("[data-rel]");if(rel)view.appendChild(rel.cloneNode(true));
  [].forEach.call(document.body.children,function(n){if(n!==view&&n.tagName!=="SCRIPT"&&!n.inert){n.inert=true;n._ff=1}});
  if(f.land)view.appendChild(el("style","","@page{size:A4 landscape;margin:0}"));
  document.body.appendChild(view);document.documentElement.classList.add("ff-on");
  [].forEach.call(view.querySelectorAll(".ff-b"),fit);if(ONE&&(!last||last===document.body)){view.tabIndex=-1;view.style.outline="none";view.focus({preventScroll:true})}else if(!hush)x.focus();else x.focus({preventScroll:true})}
function shut(){if(!view)return;view.remove();view=null;[].forEach.call(document.body.children,function(n){if(n._ff){n.inert=false;n._ff=0}});document.documentElement.classList.remove("ff-on");if(last&&last.focus)last.focus({preventScroll:true})}
function leave(){if(ONE){location.href=FB;return}if(history.state&&history.state.ff)history.back();else{history.replaceState(null,"",CL?FB:location.pathname+location.search);shut();if(CL)document.title=LT}}
function route(){if(ONE&&CL&&!/\/forms\/[a-z0-9-]+$/.test(location.pathname)){location.reload();return}if(CL){var h=/^#([fo])=([a-z0-9-]+)$/.exec(location.hash);if(h)history.replaceState(history.state,"",h[1]==="f"?at(h[2]):FB+"?office="+h[2]);
  var w=/[?&]office=([a-z]+)/.exec(location.search),n=/\/forms\/([a-z0-9-]+)$/.exec(location.pathname);if(w)chips.forEach(function(c){if(c.getAttribute("data-office")===w[1])c.click()});
  if(n&&byId[n[1]]){if(!view||cur.id!==n[1])open(n[1]);if(!ONE)document.title=byId[n[1]].title[L]+" \u00b7 "+(NE?"गभटेक नेपाल":"GovTech Nepal")}else{subject();if(view){shut();document.title=LT}}return}
  subject();var o=/^#o=([a-z]+)$/.exec(location.hash);if(o)chips.forEach(function(c){if(c.getAttribute("data-office")===o[1])c.click()});var m=/^#f=([a-z0-9-]+)$/.exec(location.hash);if(m&&byId[m[1]]){if(!view||cur.id!==m[1])open(m[1])}else shut()}
tiles.forEach(function(t){var id=t.getAttribute("data-form");if(id==="online")return;t.addEventListener("click",function(e){if(e.metaKey||e.ctrlKey||e.shiftKey)return;e.preventDefault();history.pushState({ff:1},"",at(id));route()})});
window.addEventListener("popstate",route);window.addEventListener("hashchange",route);
document.addEventListener("keydown",function(e){if(e.key==="Escape"&&view)leave()});
list();route();
})();
