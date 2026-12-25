# -*- coding: utf-8 -*-
"""把题库 JSON 打包成单文件手机刷题 HTML。纯标准库。

支持题型：单选（点选即判）、多选（勾选+提交判分）、判断（点选即判）、
简答/填空/计算类（浏览卡，点开看参考答案，不计分）。

功能：顺序/随机练习（防重复）、分套练习、错题本（自动收录+手动加入）、
题卡跳题、进度统计。数据存浏览器 localStorage，按科目名隔离。

用法: python pack_plc_quiz.py <题库.json> [-o 刷题.html]
"""
import json, os, re, argparse

# 开源版无内置形象包：表情用 emoji，首页头像用透明占位图
GIF = "data:image/gif;base64,R0lGODlhAQABAAAAACw="
SAD_EMOJI = ["\U0001f622", "\U0001f4a7", "\U0001f4aa"]
HAPPY_EMOJI = ["\U0001f389", "\U0001f604", "\u2728"]

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
<title>__SUBJECT__ · 刷题</title>
<style>
:root{--bg:#eef1f6;--card:#fff;--ink:#1c2430;--sub:#7a8699;--line:#e6eaf0;
--ok:#0e9f6e;--okbg:#e6f7f1;--bad:#e0245e;--badbg:#fdeef3;
--main:#3b6ef6;--main2:#5b8cff;--pickbg:#eef3ff;--inkbtn:#26262e;--mark:#2b46ff}
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
body{background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","HarmonyOS Sans SC","Microsoft YaHei",sans-serif;padding-bottom:24px}
.wrap{max-width:600px;margin:0 auto;padding:14px}
.hero{background:linear-gradient(135deg,#fff8f5,#ffeae5);border:1px solid #f6ddd6;border-radius:18px;padding:20px;color:#3a2f2b;box-shadow:0 6px 20px rgba(192,71,85,.10);margin-bottom:6px;display:flex;gap:14px;align-items:stretch}
.hero .htxt{flex:1;min-width:0}
.hero .himg{width:112px;max-height:180px;object-fit:cover;border-radius:14px;flex:none;align-self:center;box-shadow:0 4px 14px rgba(58,47,43,.15)}
.hero h1{font-size:21px;letter-spacing:.5px}
.hero p{opacity:.75;font-size:13px;margin-top:6px}
.stats{display:flex;gap:10px;margin-top:14px}
.stats div{flex:1;background:rgba(192,71,85,.08);border-radius:12px;padding:10px 6px;text-align:center}
.stats b{font-size:20px;display:block;color:#c04755}
.stats span{font-size:12px;opacity:.7}
h2.sec{font-size:16px;margin:18px 4px 8px;font-weight:700}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.mode{background:linear-gradient(135deg,#fff8f5,#ffeae5);border:1px solid #f6ddd6;border-radius:14px;padding:15px 14px;font-size:16px;color:#3a2f2b;box-shadow:0 3px 10px rgba(192,71,85,.08);text-align:left}
.mode small{display:block;color:#a88d86;font-size:12px;margin-top:2px}
.mode.wide{grid-column:1/-1;text-align:center}
.mode.main{background:linear-gradient(135deg,#fff8f5,#ffeae5);border-color:#e8c4c0;color:#c04755;font-weight:700;text-align:center;box-shadow:0 3px 10px rgba(192,71,85,.12)}
.mode.main small{color:#a88d86}
.mode.wrong{color:var(--bad)}
.danger{text-align:center;color:var(--sub);font-size:13px;margin-top:16px}
.danger b{color:var(--bad);cursor:pointer}
.topbar{position:sticky;top:0;z-index:9;background:rgba(238,241,246,.92);backdrop-filter:blur(8px);padding:10px 0 6px;display:none}
.topbar.show{display:flex}
.topbar button{background:var(--card);border:0;border-radius:10px;padding:8px 14px;font-size:14px;color:var(--ink);box-shadow:0 1px 4px rgba(28,36,48,.08);white-space:nowrap}
.pbar{flex:1;margin:0 10px;background:#dfe4ec;border-radius:99px;height:8px;overflow:hidden;align-self:center}
.pbar i{display:block;height:100%;background:linear-gradient(90deg,var(--main),var(--main2));border-radius:99px;transition:width .25s}
.card{background:var(--card);border-radius:18px;padding:20px 18px;box-shadow:0 2px 12px rgba(28,36,48,.06);display:none}
.card.show{display:block}
.qtag{display:inline-block;font-size:12px;color:var(--main);background:var(--pickbg);border-radius:99px;padding:3px 10px;margin-bottom:10px}
.qcount{float:right;color:var(--sub);font-size:12px;margin-top:4px}
.stem{font-size:17px;line-height:1.7;white-space:pre-wrap}
.stem img{max-width:100%;height:auto;display:block;margin:12px auto;border-radius:10px;border:1px solid var(--line)}
.opt{display:flex;align-items:center;gap:12px;width:100%;text-align:left;background:#f8f9fc;border:1.5px solid var(--line);border-radius:14px;padding:13px 14px;margin-top:11px;font-size:16px;color:var(--ink);transition:all .15s}
.opt:active{transform:scale(.985)}
.opt:disabled{cursor:default}
.opt .k{flex:none;width:30px;height:30px;border-radius:50%;background:#e8ecf3;color:var(--sub);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:14px}
.opt.picked{border-color:var(--main);background:var(--pickbg)}
.opt.picked .k{background:var(--main);color:#fff}
.opt.right{border-color:var(--ok);background:var(--okbg)}
.opt.right .k{background:var(--ok);color:#fff}
.opt.wrong{border-color:var(--bad);background:var(--badbg)}
.opt.wrong .k{background:var(--bad);color:#fff}
.judge{margin-top:14px;padding:14px;border-radius:14px;font-size:15px;display:none}
.judge.show{display:block}
.judge.bad{background:var(--badbg);color:var(--bad)}
.judge.ok{background:var(--okbg);color:var(--ok)}
.judge b{font-size:16px}
.ana{margin-top:8px;color:var(--sub);font-size:14px;white-space:pre-wrap}
.tools{display:flex;gap:10px;margin-top:12px}
.tools button{flex:1;padding:11px 0;border:1.5px solid var(--line);border-radius:12px;background:var(--card);font-size:14px;color:var(--sub)}
.tools button.star{color:var(--bad);border-color:#f3c1d1}
.tools button.submit{display:none;background:linear-gradient(135deg,var(--main),var(--main2));color:#fff;border:0;font-weight:600}
.tools button:disabled{opacity:.55}
.nav{display:flex;gap:10px;margin-top:12px}
.nav button{flex:1;padding:14px 0;border:0;border-radius:14px;font-size:16px;font-weight:600}
.nav .next{background:linear-gradient(135deg,var(--main),var(--main2));color:#fff;box-shadow:0 4px 12px rgba(59,110,246,.3)}
.nav .ghost{background:#e8ecf3;color:var(--ink)}
.nav .ink{background:rgba(255,255,255,.55);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border:1px solid rgba(255,255,255,.75);color:#3a2f2b;font-weight:600;box-shadow:0 4px 14px rgba(58,47,43,.10)}
#done{text-align:center;padding:36px 18px}
#done .dmascot{width:150px;height:150px;object-fit:contain;margin:0 auto;display:block}
#done .big{font-size:22px;font-weight:700;margin-top:8px}
#done .score{font-size:26px;font-weight:800;color:var(--main);margin-top:4px}
#done .meta{margin-top:6px}
#done .nav{margin-top:24px}
.overlay{position:fixed;inset:0;background:rgba(28,36,48,.45);z-index:30;display:none;align-items:center;justify-content:center;padding:18px}
.overlay.show{display:flex}
.sheet{background:var(--card);border-radius:16px;width:100%;max-width:520px;max-height:75vh;overflow:auto;padding:16px}
.sheet h3{font-size:16px;margin-bottom:12px}
.sheet .g{display:grid;grid-template-columns:repeat(auto-fill,minmax(48px,1fr));gap:8px}
.gnum{height:44px;border-radius:10px;border:1.5px solid var(--line);background:#f8f9fc;font-size:15px;color:var(--sub)}
.gnum.r{background:var(--okbg);border-color:var(--ok);color:var(--ok)}
.gnum.w{background:var(--badbg);border-color:var(--bad);color:var(--bad)}
.gnum.cur{box-shadow:0 0 0 2px var(--main)}
.gnum.s{background:#eef3ff;border-color:#b9ccf6;color:var(--main)}
.judge.ans{background:#f1f3f9;color:var(--ink)}
.sheet .close{width:100%;margin-top:14px;padding:12px 0;border:0;border-radius:12px;background:#e8ecf3;color:var(--ink);font-size:15px}
</style>
</head>
<body>
<div class="wrap">

<div id="home">
  <div class="hero">
    <div class="htxt">
      <h1>__SUBJECT__ · 刷题</h1>
      <p>单选 / 多选 / 判断 · 简答题看答案 · 含错题本</p>
      <div class="stats">
        <div><b>__N__</b><span>总题数</span></div>
        <div><b id="statDone">0</b><span>已答过</span></div>
        <div><b id="statWrong">0</b><span>错题本</span></div>
      </div>
    </div>
    <img class="himg" src="__M_HOME__" alt="">
  </div>
  <h2 class="sec">开始</h2>
  <div class="grid">
    <button class="mode main" onclick="start('all')">全部混合<small>__N__ 题连刷</small></button>
    <button class="mode" onclick="start('rand')">随机抽题<small>随机 20</small></button>
    <button class="mode wide" onclick="start('recite')">📖 背题模式<small>按顺序过一遍 · 题干直接配答案</small></button>
    <button class="mode wide wrong" onclick="start('wrong')">错题重练<small id="wrongHint"></small></button>
  </div>
  <h2 class="sec">按套练习</h2>
  <div class="grid" id="setArea"></div>
  <p class="danger">数据存在本机浏览器 · <b onclick="if(confirm('确定清空错题本和全部记录？')){localStorage.clear();location.reload()}">清空记录</b></p>
</div>

<div class="topbar" id="topbar">
  <button onclick="goHome()">← 返回</button>
  <button onclick="showGrid()">题卡</button>
  <div class="pbar"><i id="pfill" style="width:0%"></i></div>
</div>

<div class="card" id="card">
  <span class="qtag" id="qtag"></span><span class="qcount" id="qcount"></span>
  <div class="stem" id="stem"></div>
  <div id="opts"></div>
  <div class="judge" id="judge"></div>
  <div class="tools">
    <button class="submit" id="submitB" onclick="submitMulti()">提交判分</button>
    <button class="submit" id="ansB" onclick="toggleAns()">查看参考答案</button>
    <button class="star" id="addWrongB" onclick="addWrong()">★ 加入错题本</button>
  </div>
  <div class="nav">
    <button class="ghost" id="prevB" onclick="prev()">上一题</button>
    <button class="next" id="nextB" onclick="next()">下一题</button>
  </div>
</div>

<div class="card" id="done">
  <div id="doneInner"></div>
</div>

</div>

<div class="overlay" id="overlay" onclick="if(event.target===this)closeGrid()">
  <div class="sheet">
    <h3>浏览整卷（绿=答对 红=答错 灰=未答 蓝=简答）</h3>
    <div class="g" id="gridBox"></div>
    <button class="close" onclick="closeGrid()">关闭</button>
  </div>
</div>

<script id="bank" type="application/json">__BANK__</script>
<script>
var BANK=JSON.parse(document.getElementById('bank').textContent);
var KEY='quiz___SUBJECT___v1';
var st=JSON.parse(localStorage.getItem(KEY)||'{"wrong":{},"done":{}}');
var sess={};
var SETS=[];(function(){var seen={};BANK.forEach(function(q){if(!seen[q.set]){seen[q.set]=1;SETS.push(q.set)}})})();
function save(){localStorage.setItem(KEY,JSON.stringify(st))}
function wrongCount(){var n=0;for(var k in st.wrong)n+=st.wrong[k];return n}
function refreshStats(){
 document.getElementById('statDone').textContent=Object.keys(st.done).length;
 document.getElementById('statWrong').textContent=wrongCount();
 document.getElementById('wrongHint').textContent=wrongCount()?(wrongCount()+' 道错题待攻克'):'错题本是空的';
 var area=document.getElementById('setArea');area.innerHTML='';
 SETS.forEach(function(s){
  var c=0;BANK.forEach(function(q){if(q.set===s)c++});
  var b=document.createElement('button');b.className='mode';
  b.innerHTML=s+'<small>'+c+' 题</small>';
  b.onclick=function(){start('set:'+s)};
  area.appendChild(b);
 });
}
refreshStats();
var list=[],cur=0,picked=null,sel=[],rightN=0,recite=false;
var RKEY=KEY+':recent';
function shuffle(a){for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t}return a}
function start(mode){
 list=[];recite=mode==='recite';
 if(mode==='all')list=BANK.map(function(q){return q.n});
 else if(mode==='recite')list=BANK.map(function(q){return q.n});
 else if(mode==='rand'){
  var pool=BANK.filter(function(q){return q.type!=='short'}).map(function(q){return q.n});
  var recent=JSON.parse(localStorage.getItem(RKEY)||'[]');
  var fresh=shuffle(pool.filter(function(n){return recent.indexOf(n)<0}));
  list=fresh.slice(0,20);
  if(list.length<20){
   var rest=shuffle(pool.filter(function(n){return list.indexOf(n)<0}));
   list=list.concat(rest.slice(0,20-list.length));
  }
  localStorage.setItem(RKEY,JSON.stringify(list.concat(recent).slice(0,Math.min(120,Math.floor(pool.length/2)))));
  shuffle(list);
 }
 else if(mode==='wrong'){BANK.forEach(function(q){if(st.wrong[q.id])list.push(q.n)});if(!list.length){alert('错题本是空的');return}}
 else if(mode.indexOf('set:')===0){var s=mode.slice(4);BANK.forEach(function(q){if(q.set===s)list.push(q.n)})}
 if(!list.length){alert('没有题目');return}
 cur=0;picked=null;sel=[];rightN=0;sess={};
 document.getElementById('home').style.display='none';
 document.getElementById('done').classList.remove('show');
 document.getElementById('overlay').classList.remove('show');
 document.getElementById('topbar').classList.add('show');
 document.getElementById('card').classList.add('show');
 render();
}
function goHome(){
 if(!recite&&!confirm('返回主页？本轮进度（含临时作答记录）将丢失'))return;
 recite=false;
 document.getElementById('card').classList.remove('show');
 document.getElementById('topbar').classList.remove('show');
 document.getElementById('done').classList.remove('show');
 document.getElementById('overlay').classList.remove('show');
 document.getElementById('home').style.display='block';
 refreshStats();
}
function byN(n){return BANK[n-1]}
function sameSet(a,b){if(!a||!b)return false;return a.slice().sort().join('')===b.slice().sort().join('')}
function updWrongBtn(q){
 var b=document.getElementById('addWrongB');
 if(st.wrong[q.id]){b.disabled=true;b.textContent='✓ 已在错题本'}
 else{b.disabled=false;b.textContent='★ 加入错题本'}
}
function showJudge(q,rec){
 document.querySelectorAll('.opt').forEach(function(b){
  b.disabled=true;
  if(sameSet([b.dataset.k],q.answer.split('')))b.classList.add('right');
  if(!rec.right&&rec.k.indexOf(b.dataset.k)>=0)b.classList.add('wrong');
 });
 var j=document.getElementById('judge');
 j.className='judge show '+(rec.right?'ok':'bad');
 j.innerHTML=(rec.right?'✅ <b>答对了</b>':'❌ <b>答错了</b> · 正确答案：<b>'+q.answer+'</b>')+(q.analysis?'<div class="ana">解析：'+q.analysis+'</div>':'');
}
function render(){
 var q=byN(list[cur]);picked=null;sel=[];
 var typeTag=q.type==='multi'?' [多选]':q.type==='short'?' ['+(q.tlab||'简答')+']':recite?' [背]':'';
 document.getElementById('qtag').textContent=q.set+' · 第 '+q.qn+' 题'+typeTag;
 document.getElementById('qcount').textContent=(cur+1)+' / '+list.length;
 document.getElementById('stem').innerHTML=q.stem_html;
 var box=document.getElementById('opts');box.innerHTML='';
 Object.keys(q.options).forEach(function(k){
  var b=document.createElement('button');b.className='opt';b.dataset.k=k;
  b.innerHTML='<span class="k">'+k+'</span><span>'+q.options[k]+'</span>';
  b.onclick=function(){pick(k,b,q)};
  box.appendChild(b);
 });
 var isShort=q.type==='short';
 var j=document.getElementById('judge');
 document.getElementById('submitB').style.display=(!recite&&q.type==='multi')?'block':'none';
 document.getElementById('ansB').style.display=(recite||isShort)?'none':'block';
 document.getElementById('addWrongB').style.display=(recite||isShort)?'none':'block';
 j.className='judge';j.innerHTML='';
 if(recite){
  Object.keys(q.options).forEach(function(k){
   var b=box.querySelector('[data-k="'+k+'"]');
   b.disabled=true;b.onclick=null;
   if(sameSet([k],q.answer.split('')))b.classList.add('right');
  });
  if(isShort||!Object.keys(q.options).length){
   j.className='judge show ans';
   j.innerHTML='<b>参考答案</b>'+(q.answer?'<div class="ana" style="color:var(--ink)">'+q.answer+'</div>':'<div class="ana" style="color:var(--ink)">（页面未提供参考答案）</div>');
  }else{
   j.className='judge show ok';
   j.innerHTML='📖 <b>正确答案：<i style="font-style:normal">'+q.answer+'</i></b>'+(q.analysis?'<div class="ana">解析：'+q.analysis+'</div>':'');
  }
 }else{
  var rec=sess[q.id];
  if(rec){picked='done';showJudge(q,rec)}
 }
 document.getElementById('nextB').textContent=cur===list.length-1?(recite?'完成背题':'完成本轮'):'下一题';
 document.getElementById('prevB').style.visibility=cur===0?'hidden':'visible';
 if(!recite&&!isShort)updWrongBtn(q);
 updBar();
}
function toggleAns(){
 var q=byN(list[cur]),j=document.getElementById('judge'),b=document.getElementById('ansB');
 if(j.classList.contains('show')){j.className='judge';j.innerHTML='';b.textContent='查看参考答案';return}
 j.className='judge show ans';
 j.innerHTML='<b>参考答案</b>'+(q.answer?'<div class="ana" style="color:var(--ink)">'+q.answer+'</div>':'<div class="ana" style="color:var(--ink)">（页面未提供参考答案）</div>')+(q.analysis?'<div class="ana">解析：'+q.analysis+'</div>':'');
 b.textContent='收起答案';
}
function updBar(){
 if(recite){document.getElementById('pfill').style.width=(100*(cur+1)/list.length)+'%';return}
 var a=0,tot=0;list.forEach(function(n){var q=byN(n);if(q.type==='short')return;tot++;if(sess[q.id])a++});
 document.getElementById('pfill').style.width=(tot?100*a/tot:100)+'%';
}
function commit(q,rec){
 picked='done';sess[q.id]=rec;st.done[q.id]=1;
 if(rec.right){rightN++;delete st.wrong[q.id]}else{st.wrong[q.id]=(st.wrong[q.id]||0)+1}
 save();refreshStats();showJudge(q,rec);updWrongBtn(q);updBar();
}
function pick(k,btn,q){
 if(picked)return;
 if(q.type==='multi'){
  var i=sel.indexOf(k);
  if(i>=0){sel.splice(i,1);btn.classList.remove('picked')}
  else{sel.push(k);btn.classList.add('picked')}
  return;
 }
 commit(q,{k:[k],right:k===q.answer});
}
function submitMulti(){
 var q=byN(list[cur]);
 if(!sel.length){alert('先勾选至少一个选项');return}
 commit(q,{k:sel.slice(),right:sameSet(sel,q.answer.split(''))});
}
function addWrong(){
 var q=byN(list[cur]);
 st.wrong[q.id]=(st.wrong[q.id]||0)+1;
 save();refreshStats();updWrongBtn(q);
}
function showGrid(){
 var box=document.getElementById('gridBox');box.innerHTML='';
 list.forEach(function(n,i){
  var q=byN(n),rec=sess[q.id];
  var b=document.createElement('button');b.className='gnum';
  if(q.type==='short')b.classList.add('s');
  else if(rec)b.classList.add(rec.right?'r':'w');
  if(i===cur)b.classList.add('cur');
  b.textContent=q.qn;
  b.onclick=function(){cur=i;closeGrid();render()};
  box.appendChild(b);
 });
 document.getElementById('overlay').classList.add('show');
}
function closeGrid(){document.getElementById('overlay').classList.remove('show')}
function next(){
 if(cur===list.length-1){
  if(recite){goHome();return}
  var un=0;list.forEach(function(n){var q=byN(n);if(q.type==='short')return;if(!sess[q.id])un++});
  if(un>0&&!confirm('还有 '+un+' 题未作答，确定完成本轮？'))return;
  finish();return;
 }
 cur++;render();
}
function prev(){if(cur>0){cur--;render()}}
function finish(){
 document.getElementById('card').classList.remove('show');
 document.getElementById('topbar').classList.remove('show');
 var shortN=0,ansN=0;
 list.forEach(function(n){var q=byN(n);if(q.type==='short'){shortN++;return}if(sess[q.id])ansN++});
 var d=document.getElementById('done');d.classList.add('show');
 var acc=ansN?Math.round(100*rightN/ansN):0;
 var SAD=__M_SAD__,HAPPY=__M_HAPPY__;
 var face=acc>=70
  ?{img:HAPPY[Math.floor(Math.random()*HAPPY.length)],msg:'太棒了，继续保持〜'}
  :{img:SAD[Math.floor(Math.random()*SAD.length)],msg:'正确率低于70%〜继续加油哦'};
 document.getElementById('doneInner').innerHTML=
  '<img class="dmascot" src="'+face.img+'" alt="">'+
  '<div class="big">'+face.msg+'</div>'+
  '<div class="score">答对 '+rightN+' / '+ansN+'（'+acc+'%）</div>'+
  '<div class="meta">本轮客观题 '+ansN+' 题'+(ansN<list.length-shortN?' · 未作答的已跳过':'')+(shortN?' · 另浏览简答类 '+shortN+' 题':'')+'</div>'+
  '<div class="nav"><button class="ink" onclick="goHome()">返回主页</button></div>';
}
</script>
</body>
</html>
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bank", help="题库 JSON 路径")
    ap.add_argument("-o", "--out", default="选择题刷题.html")
    args = ap.parse_args()

    bank = json.load(open(args.bank, encoding="utf-8"))
    subj = bank[0].get("subject", "default") if bank else "default"
    key = re.sub(r"\W+", "", subj) or "quiz"

    html = (TEMPLATE
            .replace("__M_HOME__", GIF)
            .replace("__M_SAD__", json.dumps(SAD_EMOJI))
            .replace("__M_HAPPY__", json.dumps(HAPPY_EMOJI))
            .replace("quiz___SUBJECT___v1", "quiz_" + key + "_v1")
            .replace("__SUBJECT__", subj)
            .replace("__N__", str(len(bank)))
            .replace("__BANK__", json.dumps(bank, ensure_ascii=False, separators=(",", ":"))))
    leftover = re.findall(r"__[A-Z][A-Z_]*__", html)
    if leftover:
        print("警告: 未替换占位符", set(leftover))
    open(args.out, "w", encoding="utf-8").write(html)
    print("输出:", args.out, "| 大小: %.2f MB" % (os.path.getsize(args.out) / 1048576))


if __name__ == "__main__":
    main()
