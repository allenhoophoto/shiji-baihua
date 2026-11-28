# -*- coding: utf-8 -*-
"""把 app_m.html + data.json 合成单文件 index.html（移动端版），并追加 Android 适配层。"""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AND = os.path.join(ROOT, '史记Android/app/src/main/assets/index.html')

tpl = open(os.path.join(HERE, 'app_m.html'), encoding='utf-8').read()
data = json.load(open(os.path.join(HERE, 'data2.json'), encoding='utf-8'))
# 典故库：775 条全录（名/篇号/原句/释义/拼音/篇名/段号）
qp = os.path.join(HERE, 'quotes2.json')
if os.path.exists(qp):
    data['quotes'] = json.load(open(qp, encoding='utf-8'))['q']
    print('quotes', len(data['quotes']))

# 重新序列化并转义 <，避免 </script> 提前闭合
ds = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

# 繁→简 单字表（逐字 1:1，保证偏移不变，搜索时正文与关键词都归一后再比）
def simp_map(d):
    from opencc import OpenCC
    cc = OpenCC('t2s')
    chars = set()
    for j in d['juan']:
        chars.update(j.get('name','')); chars.update(j.get('vol',''))
        for x in j.get('paras',[]): chars.update(x)
        for x in j.get('p',[]): chars.update(x)
    for ch in (chr(c) for c in range(0x4E00, 0xA000)): chars.add(ch)
    m = {}
    for ch in chars:
        r = cc.convert(ch)
        if len(r) == 1 and r != ch: m[ch] = r
    return m
sm = simp_map(data)
ss = json.dumps(sm, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
print('simp map', len(sm), 'bytes', len(ss))

html = tpl.replace('/*__DATA__*/', ds).replace('/*__SIMP__*/', ss)

# 十表数据
bp = os.path.join(HERE, 'biao.json')
bs = '{}'
if os.path.exists(bp):
    bs = open(bp, encoding='utf-8').read().replace('<', '\\u003c')
html = html.replace('/*__BIAO__*/', bs)

ADAPTER = """
<style id="android-adapter">
/* 底部 tab / 阅读页 安全区 */
.tabs{padding-bottom:var(--sab)}
.reader{padding-bottom:0}
.fab{bottom:calc(22px + var(--sab))}
</style>
<script>
(function(){
  var AND = (typeof window.Android !== 'undefined');
  if (AND) document.documentElement.classList.add('in-app');
  /* 返回键：页面优先消费，返回 false 才让系统退出 */
  window.__back = function(){
    var se=$('#search'), sh=$('#sheet'), rd=$('#reader'), mk=$('#marks'), qs=$('#qs'), pe=$('#pers');
    var bs=document.getElementById('bao');
    if (bs && bs.classList.contains('on')) { closeBaoShu(); return true; }
    var st=document.getElementById('story');
    if (st && st.classList.contains('on')) { closeStory(); return true; }
    if (se && se.classList.contains('on')) { closeSearch(); return true; }
    if (mk && mk.classList.contains('on')) { closeMarks(); return true; }
    if (sh && sh.classList.contains('on')) { closeSheet(); return true; }
    if (qs && qs.classList.contains('on')) { closeQuote(); return true; }
    if (pe && pe.classList.contains('on')) { closePerson(); return true; }
    if (rd && rd.classList.contains('on')) { closeReader(false); return true; }
    return false;
  };
  /* 状态栏图标明暗跟随主题 */
  var _st = setTheme;
  setTheme = function(t){
    _st(t);
    try { if (AND && window.Android.setNight) Android.setNight(t==='night'); } catch(e){}
  };
  try { if (AND && window.Android.setNight) Android.setNight(S.theme==='night'); } catch(e){}
})();
</script>
"""

html = html.replace('</body>', ADAPTER + '</body>')

open(os.path.join(HERE, 'index_mobile.html'), 'w', encoding='utf-8').write(html)
os.makedirs(os.path.dirname(AND), exist_ok=True)
shutil.copyfile(os.path.join(HERE, 'index_mobile.html'), AND)
print('index.html chars', len(html), 'bytes', os.path.getsize(AND))
