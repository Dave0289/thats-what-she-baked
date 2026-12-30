"""Build the public page (index.html at the repo root) from the design source dev/design/Main.dc.html.
Run from anywhere:  python dev/tools/build_site.py
"""
import re
from pathlib import Path
DEV = Path(__file__).resolve().parents[1]
ROOT = DEV.parent
src=(DEV/'design'/'Main.dc.html').read_text(encoding='utf-8')
ids={'37c39501c3a6fe7f30647a5ad36a18e1':'logo.jpg','9d395214952b22c2f8c97a8f5cfb75dd':'pop.png','712bf7b018e0ca2d78ae599c6c37fd7d':'cakecicle.png','7a7fe7a0fdf3d660c6f27352c64d2392':'krispie.png','5eff8a3b96e47d5b1335d6acb9247ac1':'pretzel.png','44980e1c552c60e717bbe1a77b87ba85':'oreo.png','ceb4ddb3f651cdfdf74884758714cb4d':'b1.png','d65f3934e085b37391164627416187a4':'b2.png','5daca26d56ab0cb3cc586bb8f2411ec2':'b3.png','4619c9ee3ecf19f80af1bcc44affbb36':'b4.png','539166e967bb1e5399754f02d8f9320f':'custom.png','713f9e9048c45e52841387fcf2853643':'t_dark.png','ca3724fc1b01a007dc6ef00c7b504f5e':'t_white.png','7c65209f6ab183859c21abe1a41fd57d':'t_rasp.png','2fd3ee3b4c1d0b808b07a4461dfad5e8':'t_box.png','611620ec21aaa8515d6edc41a05ddad7':'s_classic.png','b75c5d32f157b9e018db29217f2f53eb':'s_pearl.png','8f7477a77008af87ad1c52e367abeca8':'s_grand.png'}
for k,v in ids.items(): src=src.replace('/_blob/'+k,'images/'+v)
js=re.search(r'return \{(.*?)\};\s*\}\s*\}',src,re.S).group(1)
js=re.sub(r"accent:.*?\n",'',js)
js=re.sub(r'(?m)^(\s*)(\w+):',r'\1"\2":',js)            # top-level keys
js=re.sub(r'([{,]\s*)(\w+):',r'\1"\2":',js)              # object keys
js=js.replace("\\'","'")
data=eval('{'+js+'}')
body=re.search(r'<x-dc>(.*)</x-dc>',src,re.S).group(1)
helmet=re.search(r'<helmet>(.*?)</helmet>',body,re.S).group(1)
body=re.sub(r'<helmet>.*?</helmet>','',body,flags=re.S)
def loop(m):
    lst,var,inner=m.group(1),m.group(2),m.group(3)
    if lst=='markets':  # live list: keep one template, filled by script
        tpl=re.sub(r'\{\{\s*m\.(\w+)\s*\}\}',r'%\1%',inner)
        return '<template id="market-tpl">'+tpl+'</template><p id="market-empty" style="margin:0;font-size:19px">Our market dates are coming soon. Check back here soon!</p>'
    return ''.join(re.sub(r'\{\{\s*'+var+r'\.(\w+)\s*\}\}',lambda x:it[x.group(1)],inner) for it in data[lst])
body=re.sub(r'<sc-for list="\{\{(\w+)\}\}" as="(\w+)"[^>]*>(.*?)</sc-for>',loop,body,flags=re.S)
body=body.replace('{{accent}}','#973C10')
body=re.sub(r'<img (?![^>]*logo\.jpg)',r'<img loading="lazy" ',body)
assert '{{' not in body, re.findall(r'\{\{.*?\}\}',body)
script='''<script>
(function(){
  var API="https://api.thatswhatshebaked.shop/events";
  var list=document.getElementById("market-list"), tpl=document.getElementById("market-tpl");
  function t(s){if(!s)return"";var p=s.split(":"),h=+p[0],m=+p[1];return((h%12)||12)+(m?":"+String(m).padStart(2,"0"):"")+(h<12?" AM":" PM");}
  function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});}
  fetch(API,{cache:"no-store"}).then(function(r){return r.json();}).then(function(evs){
    var today=new Date();today.setMinutes(today.getMinutes()-today.getTimezoneOffset());today=today.toISOString().slice(0,10);
    evs=evs.filter(function(e){return e.date>=today;}).slice(0,8);
    if(!evs.length)return;
    document.getElementById("market-empty").remove();
    evs.forEach(function(e){
      var d=new Date(e.date+"T12:00:00");
      var v={mon:d.toLocaleString("en-US",{month:"short"}).toUpperCase(),day:d.getDate(),dow:d.toLocaleString("en-US",{weekday:"short"}),
        name:e.name,time:[e.start?t(e.start)+(e.end?" – "+t(e.end):""):"",e.note].filter(Boolean).join(" · "),addr:e.address||"",
        map:e.address?"https://www.google.com/maps/search/?api=1&query="+encodeURIComponent(e.address):"#markets"};
      list.insertAdjacentHTML("beforeend",tpl.innerHTML.replace(/%(\\w+)%/g,function(_,k){return esc(v[k]);}));
      var last=list.lastElementChild; if(!e.address){var a=last.querySelector(".mk-addr");if(a)a.remove();}
      if(!v.time){var tp=last.querySelector("h3+p");if(tp&&!tp.classList.contains("mk-addr"))tp.remove();}
    });
  }).catch(function(){});
})();
</script>'''
css=re.search(r'(@media \(max-width: 700px\)\{.*\}\})',helmet).group(1) if '@media' in helmet else ''
helmet=helmet.replace(css,'')
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>That's What She Baked. | Innocent until proven delicious.</title>
<meta name="description" content="Hand-dipped pretzels, Oreos, rice krispies and truffles, plus fresh-baked cookies and mini cakes. Find us at the farmers market in Punta Gorda.">
<link rel="canonical" href="https://thatswhatshebaked.shop/">
<link rel="icon" type="image/png" href="images/favicon.png">
<link rel="apple-touch-icon" href="images/favicon.png">
<meta property="og:type" content="website">
<meta property="og:title" content="That's What She Baked.">
<meta property="og:description" content="Innocent until proven delicious. Hand-dipped treats at local farmers markets in Punta Gorda, FL.">
<meta property="og:url" content="https://thatswhatshebaked.shop/">
<meta property="og:image" content="https://thatswhatshebaked.shop/images/logo.jpg">
{helmet.strip()}
<style>html{{scroll-behavior:smooth}} img{{max-width:100%}} *{{box-sizing:border-box}}
{css}
@media (max-width:700px){{ #dipped article img{{aspect-ratio:16/9 !important}} }}
</style>
</head>
<body>{body}{script}</body>
</html>
'''
(ROOT/'index.html').write_text(html,encoding='utf-8')
print('ok', len(html))
