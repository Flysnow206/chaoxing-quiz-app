# -*- coding: utf-8 -*-
"""把题库 JSON 打包成单文件手机刷题 HTML。

用法: python pack_plc_quiz.py <题库.json> [-o 刷题.html]
"""
import json, os, sys, argparse

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
<title>选择题总复习 · 刷题</title>
<style>
:root{--bg:#eef1f6;--card:#fff;--ink:#1c2430;--sub:#7a8699;--line:#e6eaf0;
--ok:#0e9f6e;--okbg:#e6f7f1;--bad:#e0245e;--badbg:#fdeef3;
--main:#3b6ef6;--main2:#5b8cff;--pickbg:#eef3ff}
*{box-sizing:border-box;margin:0;padding:0;-webkit-tap-highlight-color:transparent}
body{background:var(--bg);color:var(--ink);font:16px/1.65 -apple-system,"PingFang SC","HarmonyOS Sans SC","Microsoft YaHei",sans-serif;padding-bottom:24px}
.wrap{max-width:600px;margin:0 auto;padding:14px}
.hero{background:linear-gradient(135deg,var(--main),var(--main2));border-radius:18px;padding:26px 22px;color:#fff;box-shadow:0 8px 24px rgba(59,110,246,.25);margin-bottom:14px}
.hero h1{font-size:22px;letter-spacing:.5px}
.hero p{opacity:.85;font-size:13px;margin-top:6px}
.stats{display:flex;gap:10px;margin-top:14px}
.stats div{flex:1;background:rgba(255,255,255,.16);border-radius:12px;padding:10px 6px;text-align:center}
.stats b{font-size:20px;display:block}
.stats span{font-size:12px;opacity:.85}
h2.sec{font-size:14px;color:var(--sub);margin:16px 4px 8px;font-weight:600}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.mode{background:var(--card);border:0;border-radius:14px;padding:16px 14px;font-size:16px;color:var(--ink);box-shadow:0 2px 8px rgba(28,36,48,.05);text-align:left;position:relative}
.mode small{display:block;color:var(--sub);font-size:12px;margin-top:2px}
.mode.wide{grid-column:1/-1;text-align:center;font-size:17px;padding:15px}
.mode.main{background:linear-gradient(135deg,var(--main),var(--main2));color:#fff;font-size:17px;text-align:center}
.mode.main small{color:rgba(255,255,255,.8)}
.danger{text-align:center;color:var(--sub);font-size:13px;margin-top:16px}
.danger b{color:var(--bad);cursor:pointer}
.topbar{position:sticky;top:0;z-index:9;background:rgba(238,241,246,.92);backdrop-filter:blur(8px);padding:10px 0 6px;display:none}
.topbar.show{display:flex}
.topbar button{background:var(--card);border:0;border-radius:10px;padding:8px 14px;font-size:14px;color:var(--ink);box-shadow:0 1px 4px rgba(28,36,48,.08)}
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
.nav{display:flex;gap:10px;margin-top:16px}
.nav button{flex:1;padding:14px 0;border:0;border-radius:14px;font-size:16px;font-weight:600}
.nav .next{background:linear-gradient(135deg,var(--main),var(--main2));color:#fff;box-shadow:0 4px 12px rgba(59,110,246,.3)}
.nav .ghost{background:#e8ecf3;color:var(--ink)}
#done{text-align:center;padding:36px 18px}
#done .emoji{font-size:52px}
#done .big{font-size:26px;font-weight:700;margin-top:10px}
#done .meta{margin-top:6px}
#done .nav{margin-top:24px}
</style>
</head>
<body>
<div class="wrap">

<div id="home">
  <div class="hero">
    <h1>选择题总复习</h1>
    <p>含正确答案与错题本 · 数据仅存本机</p>
    <div class="stats">
      <div><b>__N__</b><span>总题数</span></div>
      <div><b id="statDone">0</b><span>已答过</span></div>
      <div><b id="statWrong">0</b><span>错题本</span></div>
    </div>
  </div>
  <h2 class="sec">开始</h2>
  <div class="grid">
    <button class="mode main" onclick="start('all')">全部混合<small>__N__ 题连刷</small></button>
    <button class="mode" onclick="start('rand')">随机抽题<small>从全部题随机 20</small></button>
    <button class="mode wide" onclick="start('wrong')">错题重练<small id="wrongHint"></small></button>
  </div>
  <h2 class="sec">按套练习</h2>
  <div class="grid">
__SETBUTTONS__
  </div>
  <p class="danger">数据存在本机浏览器 · <b onclick="if(confirm('确定清空错题本和全部记录？')){localStorage.clear();location.reload()}">清空记录</b></p>
</div>

<div class="topbar" id="topbar">
  <button onclick="goHome()">← 返回</button>
  <div class="pbar"><i id="pfill" style="width:0%"></i></div>
</div>

<div class="card" id="card">
  <span class="qtag" id="qtag"></span><span class="qcount" id="qcount"></span>
  <div class="stem" id="stem"></div>
  <div id="opts"></div>
  <div class="judge" id="judge"></div>
  <div class="nav">
    <button class="ghost" id="prevB" onclick="prev()">上一题</button>
    <button class="next" id="nextB" onclick="next()">下一题</button>
  </div>
</div>

<div class="card" id="done">
  <div id="doneInner"></div>
</div>

</div>
<script id="bank" type="application/json">__BANK__</script>
<script>
var BANK=JSON.parse(document.getElementById('bank').textContent);
var KEY='quiz_'+location.pathname.split('/').pop().replace(/\\W/g,'');
var st=JSON.parse(localStorage.getItem(KEY)||'{"wrong":{},"done":{}}');
function save(){localStorage.setItem(KEY,JSON.stringify(st))}
function wrongCount(){var n=0;for(var k in st.wrong)n+=st.wrong[k];return n}
function refreshStats(){
 document.getElementById('statDone').textContent=Object.keys(st.done).length;
 document.getElementById('statWrong').textContent=wrongCount();
 document.getElementById('wrongHint').textContent=wrongCount()?('当前 '+wrongCount()+' 道错题待攻克'):'错题本是空的';
}
refreshStats();
var list=[],cur=0,picked=null,rightN=0;
function start(mode){
 list=[];
 if(mode==='all')list=BANK.map(function(q){return q.n});
 else if(mode==='rand'){var a=BANK.map(function(q){return q.n});for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t}list=a.slice(0,20)}
 else if(mode==='wrong'){BANK.forEach(function(q){if(st.wrong[q.id])list.push(q.n)});if(!list.length){alert('错题本是空的，先做练习');return}}
 else BANK.forEach(function(q){if(q.set===mode)list.push(q.n)});
 cur=0;picked=null;rightN=0;
 document.getElementById('home').style.display='none';
 document.getElementById('done').classList.remove('show');
 document.getElementById('topbar').classList.add('show');
 document.getElementById('card').classList.add('show');
 render();
}
function goHome(){
 if(picked===null&&cur>0&&!confirm('本轮还没答完，确定返回主页？'))return;
 document.getElementById('card').classList.remove('show');
 document.getElementById('topbar').classList.remove('show');
 document.getElementById('done').classList.remove('show');
 document.getElementById('home').style.display='block';
 refreshStats();
}
function byN(n){return BANK[n-1]}
function render(){
 var q=byN(list[cur]);picked=null;
 document.getElementById('qtag').textContent=q.set+' · 第 '+q.qn+' 题';
 document.getElementById('qcount').textContent=(cur+1)+' / '+list.length;
 document.getElementById('stem').innerHTML=q.stem_html;
 var box=document.getElementById('opts');box.innerHTML='';
 Object.keys(q.options).forEach(function(k){
  var b=document.createElement('button');b.className='opt';b.dataset.k=k;
  b.innerHTML='<span class="k">'+k+'</span><span>'+q.options[k]+'</span>';
  b.onclick=function(){pick(k,b,q)};
  box.appendChild(b);
 });
 var j=document.getElementById('judge');j.className='judge';j.innerHTML='';
 document.getElementById('nextB').textContent=cur===list.length-1?'完成本轮':'下一题';
 document.getElementById('prevB').style.visibility=cur===0?'hidden':'visible';
 updBar();
}
function updBar(){
 document.getElementById('pfill').style.width=(100*(cur+(picked?1:0))/list.length)+'%';
}
function pick(k,btn,q){
 if(picked)return;picked=k;st.done[q.id]=1;
 var right=k===q.answer;
 if(right){rightN++;delete st.wrong[q.id]}else{st.wrong[q.id]=(st.wrong[q.id]||0)+1}
 save();
 document.querySelectorAll('.opt').forEach(function(b){
  b.disabled=true;
  if(b.dataset.k===q.answer)b.classList.add('right');
  if(b.dataset.k===k&&!right)b.classList.add('wrong');
 });
 var j=document.getElementById('judge');
 j.className='judge show '+(right?'ok':'bad');
 j.innerHTML=(right?'✅ <b>答对了</b>':'❌ <b>答错了</b> · 正确答案 <b>'+q.answer+'</b>')+(q.analysis?'<div class="ana">解析：'+q.analysis+'</div>':'');
 updBar();
}
function next(){
 if(picked===null){alert('先选一个答案');return}
 if(cur===list.length-1){finish();return}
 cur++;render();
}
function prev(){if(cur>0){cur--;render()}}
function finish(){
 document.getElementById('card').classList.remove('show');
 document.getElementById('topbar').classList.remove('show');
 var d=document.getElementById('done');d.classList.add('show');
 var acc=Math.round(100*rightN/list.length);
 document.getElementById('doneInner').innerHTML=
  '<div class="emoji">'+(acc>=90?'🏆':acc>=70?'👍':'💪')+'</div>'+
  '<div class="big">答对 '+rightN+' / '+list.length+'</div>'+
  '<div class="meta">正确率 '+acc+'% · 答错的已进错题本</div>'+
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
    sets = sorted({q["set"] for q in bank})
    set_buttons = "\n".join(
        '<button class="mode" onclick="start(\'%s\')">%s</button>' % (s, s) for s in sets)
    html = (TEMPLATE.replace("__BANK__", json.dumps(bank, ensure_ascii=False, separators=(",", ":")))
            .replace("__N__", str(len(bank)))
            .replace("__SETBUTTONS__", set_buttons))
    open(args.out, "w", encoding="utf-8").write(html)
    print("输出:", args.out, "大小: %.2f MB" % (os.path.getsize(args.out) / 1048576))


if __name__ == "__main__":
    main()
