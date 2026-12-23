"""把题库 JSON 打包成单文件手机刷题 HTML。

v4: 科目分区不混刷（含分科错题本）；支持单选/多选/判断；题卡跳题；可手动加入错题本。

用法: python pack_plc_quiz.py <题库.json> [-o 刷题.html]
"""
import json, os, argparse

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
<title>题库总复习 · 刷题</title>
<style>
:root{--bg:#eef1f6;--card:#fff;--ink:#1c2430;--sub:#7a8699;--line:#e6eaf0;
--ok:#0e9f6e;--okbg:#e6f7f1;--bad:#e0245e;--badbg:#fdeef3;
--main:#3b6ef6;--main2:#5b8cff;--pickbg:#eef3ff}
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
body{background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","HarmonyOS Sans SC","Microsoft YaHei",sans-serif;padding-bottom:24px}
.wrap{max-width:600px;margin:0 auto;padding:14px}
.hero{background:linear-gradient(135deg,var(--main),var(--main2));border-radius:18px;padding:26px 22px;color:#fff;box-shadow:0 8px 24px rgba(59,110,246,.25);margin-bottom:6px}
.hero h1{font-size:22px;letter-spacing:.5px}
.hero p{opacity:.85;font-size:13px;margin-top:6px}
.stats{display:flex;gap:10px;margin-top:14px}
.stats div{flex:1;background:rgba(255,255,255,.16);border-radius:12px;padding:10px 6px;text-align:center}
.stats b{font-size:20px;display:block}
.stats span{font-size:12px;opacity:.85}
h2.sec{font-size:16px;margin:18px 4px 8px;font-weight:700}
h2.sec small{font-weight:400;color:var(--sub);font-size:12px;margin-left:6px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.mode{background:var(--card);border:0;border-radius:14px;padding:15px 14px;font-size:16px;color:var(--ink);box-shadow:0 2px 8px rgba(28,36,48,.05);text-align:left}
.mode small{display:block;color:var(--sub);font-size:12px;margin-top:2px}
.mode.wide{grid-column:1/-1;text-align:center}
.mode.main{background:linear-gradient(135deg,var(--main),var(--main2));color:#fff;text-align:center}
.mode.main small{color:rgba(255,255,255,.8)}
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
#done{text-align:center;padding:36px 18px}
#done .emoji{font-size:52px}
#done .big{font-size:26px;font-weight:700;margin-top:10px}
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
.sheet .close{width:100%;margin-top:14px;padding:12px 0;border:0;border-radius:12px;background:#e8ecf3;color:var(--ink);font-size:15px}
</style>
</head>
<body>
<div class="wrap">

<div id="home">
  <div class="hero">
    <h1>题库总复习</h1>
    <p>单选 / 多选 / 判断 · 含正确答案与分科错题本</p>
    <div class="stats">
      <div><b id="statN">0</b><span>总题数</span></div>
      <div><b id="statDone">0</b><span>已答过</span></div>
      <div><b id="statWrong">0</b><span>错题本</span></div>
    </div>
  </div>
  <div id="subjectArea"></div>
  <p class="danger">数据存在本机浏览器 · 各科目独立 · <b onclick="if(confirm('确定清空全部错题本和记录？')){localStorage.clear();location.reload()}">清空记录</b></p>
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
    <h3>浏览整卷（绿=答对 红=答错 灰=未答）</h3>
    <div class="g" id="gridBox"></div>
    <button class="close" onclick="closeGrid()">关闭</button>
  </div>
</div>

<script id="bank" type="application/json">__BANK__</script>
<script>
var BANK=JSON.parse(document.getElementById('bank').textContent);
var KEY='quiz_subjects_v4';
var st=JSON.parse(localStorage.getItem(KEY)||'{"wrong":{},"done":{}}');
var sess={};   // 本轮作答记录 {qid:{k:[字母], right}}
var QMAP={}; BANK.forEach(function(q){QMAP[q.id]=q});
function save(){localStorage.setItem(KEY,JSON.stringify(st))}
function wrongCount(subject){
 var n=0;for(var id in st.wrong){var q=QMAP[id];if(q&&(!subject||q.subject===subject))n+=st.wrong[id]}
 return n;
}
function subjectCount(subject){
 var n=0;BANK.forEach(function(q){if(q.subject===subject)n++});return n;
}
function subjectSets(subject){
 var seen={},out=[];BANK.forEach(function(q){if(q.subject===subject&&!seen[q.set]){seen[q.set]=1;out.push(q.set)}});return out;
}
function subjects(){
 var seen={},out=[];BANK.forEach(function(q){if(!seen[q.subject]){seen[q.subject]=1;out.push(q.subject)}});return out;
}
function refreshStats(){
 var totW=0,doneN=Object.keys(st.done).length;
 for(var id in st.wrong)totW+=st.wrong[id];
 document.getElementById('statN').textContent=BANK.length;
 document.getElementById('statDone').textContent=doneN;
 document.getElementById('statWrong').textContent=totW;
 renderHome();
}
function renderHome(){
 var area=document.getElementById('subjectArea');area.innerHTML='';
 subjects().forEach(function(su){
  var h=document.createElement('h2');h.className='sec';
  var sets=subjectSets(su);
  h.innerHTML=su+'<small>'+subjectCount(su)+' 题 · '+sets.length+' 套</small>';
  area.appendChild(h);
  var g=document.createElement('div');g.className='grid';
  function btn(cls,html,fn){var b=document.createElement('button');b.className='mode '+cls;b.innerHTML=html;b.onclick=fn;g.appendChild(b)}
  btn('main','全部混合<small>'+subjectCount(su)+' 题连刷</small>',function(){start('all',su)});
  btn('','随机抽题<small>本科目随机 20</small>',function(){start('rand',su)});
  btn('wrong wide','错题重练<small id="wh_'+su+'"></small>',function(){start('wrong',su)});
  var wh=g.querySelector('#wh_'+su),w=wrongCount(su);
  wh.textContent=w?(w+' 道错题待攻克'):'错题本是空的';
  sets.forEach(function(s){
   var c=0;BANK.forEach(function(q){if(q.set===s)c++});
   btn('',s+'<small>'+c+' 题</small>',function(){start('set:'+s)});
  });
  area.appendChild(g);
 });
}
refreshStats();
var list=[],cur=0,picked=null,sel=[],rightN=0;
function start(mode,subject){
 list=[];
 if(mode==='all')BANK.forEach(function(q){if(q.subject===subject)list.push(q.n)});
 else if(mode==='rand'){var a=[];BANK.forEach(function(q){if(q.subject===subject)a.push(q.n)});
  for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t}list=a.slice(0,20)}
 else if(mode==='wrong'){BANK.forEach(function(q){if(st.wrong[q.id]&&q.subject===subject)list.push(q.n)});if(!list.length){alert('该科目的错题本是空的');return}}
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
 if(!confirm('返回主页？本轮进度（含临时作答记录）将丢失'))return;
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
 j.innerHTML=(rec.right?'✅ <b>答对了</b>':'❌ <b>答错了</b> · 正确答案：<b>'+(q.type==='multi'?'':'')+q.answer+'</b>')+(q.analysis?'<div class="ana">解析：'+q.analysis+'</div>':'');
}
function render(){
 var q=byN(list[cur]);picked=null;sel=[];
 document.getElementById('qtag').textContent=q.subject+' · '+q.set+' · 第 '+q.qn+' 题'+(q.type==='multi'?' [多选]':'');
 document.getElementById('qcount').textContent=(cur+1)+' / '+list.length;
 document.getElementById('stem').innerHTML=q.stem_html;
 var box=document.getElementById('opts');box.innerHTML='';
 Object.keys(q.options).forEach(function(k){
  var b=document.createElement('button');b.className='opt';b.dataset.k=k;
  b.innerHTML='<span class="k">'+k+'</span><span>'+q.options[k]+'</span>';
  b.onclick=function(){pick(k,b,q)};
  box.appendChild(b);
 });
 var sb=document.getElementById('submitB');
 sb.style.display=q.type==='multi'?'block':'none';
 var j=document.getElementById('judge');j.className='judge';j.innerHTML='';
 var rec=sess[q.id];
 if(rec){
  picked='done';
  showJudge(q,rec);
 }
 document.getElementById('nextB').textContent=cur===list.length-1?'完成本轮':'下一题';
 document.getElementById('prevB').style.visibility=cur===0?'hidden':'visible';
 updWrongBtn(q);updBar();
}
function updBar(){
 var a=0;list.forEach(function(n){if(sess[byN(n).id])a++});
 document.getElementById('pfill').style.width=(100*a/list.length)+'%';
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
 var rec={k:[k],right:k===q.answer};
 commit(q,rec);
}
function submitMulti(){
 var q=byN(list[cur]);
 if(!sel.length){alert('先勾选至少一个选项');return}
 var rec={k:sel.slice(),right:sameSet(sel,q.answer.split(''))};
 commit(q,rec);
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
  if(rec)b.classList.add(rec.right?'r':'w');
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
  var un=0;list.forEach(function(n){if(!sess[byN(n).id])un++});
  if(un>0&&!confirm('还有 '+un+' 题未作答，确定完成本轮？'))return;
  finish();return;
 }
 cur++;render();
}
function prev(){if(cur>0){cur--;render()}}
function finish(){
 document.getElementById('card').classList.remove('show');
 document.getElementById('topbar').classList.remove('show');
 var ansN=list.filter(function(n){return sess[byN(n).id]}).length;
 var d=document.getElementById('done');d.classList.add('show');
 var acc=ansN?Math.round(100*rightN/ansN):0;
 document.getElementById('doneInner').innerHTML=
  '<div class="emoji">'+(acc>=90?'🏆':acc>=70?'👍':'💪')+'</div>'+
  '<div class="big">答对 '+rightN+' / '+ansN+'</div>'+
  '<div class="meta">本轮 '+list.length+' 题，已作答 '+ansN+' 题，正确率 '+acc+'%'+(ansN<list.length?' · 未作答的已跳过':'')+'</div>'+
  '<div class="nav"><button class="next" onclick="goHome()">返回主页</button></div>';
}
</script>
</body>
</html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bank", help="题库 JSON 路径")
    ap.add_argument("-o", "--out", default="选择题刷题.html")
    args = ap.parse_args()
    bank = json.load(open(args.bank, encoding="utf-8"))
    html = TEMPLATE.replace("__BANK__", json.dumps(bank, ensure_ascii=False, separators=(",", ":")))
    open(args.out, "w", encoding="utf-8").write(html)
    print("输出:", args.out, "大小: %.2f MB" % (os.path.getsize(args.out) / 1048576))


if __name__ == "__main__":
    main()
