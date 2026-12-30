// Generate the online compatibility edition without changing the standalone build.
const fs = require('fs');
const path = require('path');
const babel = require('@babel/core');
const acorn = require('acorn');
const root = __dirname;
const dist = path.join(root,'dist');
const out = path.join(dist,'tv');
fs.mkdirSync(out,{recursive:true});
const html = fs.readFileSync(path.join(dist,'index.html'),'utf8');
const check = (code,name) => {try {acorn.parse(code,{ecmaVersion:5,sourceType:'script'});} catch(e) {throw Error(name+': '+e.message);} };
const polyfills = fs.readFileSync(require.resolve('core-js-bundle/minified.js'),'utf8');
const dom = `
(function(){
 var p=window.Element&&Element.prototype;
 if(p&&!p.matches)p.matches=p.msMatchesSelector||p.webkitMatchesSelector||function(s){var a=(this.ownerDocument||document).querySelectorAll(s);for(var i=0;i<a.length;i++)if(a[i]===this)return true;return false;};
 if(p&&!p.closest)p.closest=function(s){for(var n=this;n&&n.nodeType===1;n=n.parentElement)if(n.matches(s))return n;return null;};
 if(!window.matchMedia)window.matchMedia=function(){return {matches:false,addListener:function(){},removeListener:function(){}};};
 if(!window.performance)window.performance={};if(!window.performance.now)window.performance.now=function(){return Date.now();};
})();
`;
check(dom,'DOM polyfills');fs.writeFileSync(path.join(out,'polyfills.js'),polyfills+'\n'+dom);
let count=0;
let tv=html.replace(/<script>([\s\S]*?)<\/script>/g,(_,code)=>{
 const name='part-'+String(++count).padStart(2,'0')+'.js';
 // Large image banks contain only static data, plus top-level const declarations.
 // Verify every generated script as ES5; fall back to Babel if necessary.
 let result;
 if(code.length>500000){
   result=code.replace(/^(\s*)const (?=[A-Za-z_$][\w$]*\s*=)/gm,'$1var ');
   try{check(result,name);}catch(e){result=null;}
 }
 if(result==null){
   result=babel.transformSync(code,{babelrc:false,configFile:false,sourceType:'script',
      presets:[[require.resolve('@babel/preset-env'),{targets:{chrome:'30'},modules:false,bugfixes:true}]],
      comments:false,compact:true}).code;
 }
 check(result,name);
 fs.writeFileSync(path.join(out,name),result);
 return '<script src="tv/'+name+'"></script>';
});
if(count<10)throw Error('Missing inline scripts');
const boot=`<script>
(function(){
 var box=document.getElementById('view'),failed=false;
 function report(message){failed=true;var p=document.createElement('p');p.style.cssText='color:#f4e7c7;padding:16px;font:18px Arial;white-space:pre-wrap;word-break:break-word';p.appendChild(document.createTextNode('Ошибка TV-версии: '+message));box.innerHTML='';box.appendChild(p);}
 window.addEventListener('error',function(e){if(!box.querySelector('.screen')||!e.message)report(e.message||('Не загрузился файл '+(e.target&&e.target.src||'')));},true);
 window.setTimeout(function(){if(!failed&&!box.querySelector('.screen'))report('Меню не запустилось. Проверьте подключение к интернету и откройте tv-check.html.');},25000);
})();
</script><script src="tv/polyfills.js"></script>`;
tv=tv.replace('<main id="view" tabindex="-1"></main>','<main id="view" tabindex="-1"><p style="padding:1em;color:#f4e7c7">Загрузка совместимой TV-версии…</p></main>');
tv=tv.replace('<script src="tv/part-01.js"></script>',boot+'<script src="tv/part-01.js"></script>');
tv=tv.replace('</style>',fs.readFileSync(path.join(root,'tv-compat.css'),'utf8')+'\n</style>');
// Force TV navigation by default in this edition, while preserving the manual toggle.
tv=tv.replace('<title>Аукцион загадочных артефактов</title>','<title>Аукцион загадочных артефактов · TV</title>');
// The small boot script runs before app.js; an explicitly saved preference wins.
tv=tv.replace('<script src="tv/polyfills.js"></script>','<script>try{if(localStorage.getItem("artifact-remote-mode")===null)localStorage.setItem("artifact-remote-mode","1")}catch(e){}</script><script src="tv/polyfills.js"></script>');
fs.writeFileSync(path.join(dist,'tv.html'),tv);
fs.copyFileSync(path.join(root,'tv-check.html'),path.join(dist,'tv-check.html'));
console.log('TV compatibility: '+count+' scripts validated as ES5');
