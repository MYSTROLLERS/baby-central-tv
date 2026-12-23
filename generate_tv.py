#!/usr/bin/env python3
"""
Generate the Baby Central TV display index.html for GitHub Pages.
Auto-cycling JavaScript slideshow, no sign-in required.
Writes: ~/workspace/baby-central-babies/tv-site/index.html
"""
import json, os, re, urllib.request

# Babies TV (Mike Dec 22 2026): staff-approved birth-form babies merge
# into the Dimples list. Public feed = names/kind/date only.
TV_FEED = "https://sywoefzcfpeazlfdgltk.supabase.co/functions/v1/gift-money"

def norm_names(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())

def fetch_approved_babies():
    try:
        req = urllib.request.Request(
            TV_FEED, data=json.dumps({"action": "tv-babies"}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.load(r)
        babies = d.get("babies") or []
        print(f"Approved birth babies from feed: {len(babies)}")
        return babies
    except Exception as e:  # board must never break on feed trouble
        print(f"WARNING tv-babies feed failed ({e}); Dimples list only")
        return []

WORKSPACE = os.path.expanduser("~/workspace/baby-central-babies")
HIDDEN = os.path.join(WORKSPACE, "hidden_files")
TV_SITE = os.path.join(WORKSPACE, "tv-site")
COUNT = 27  # births shown in the rotation (3 pages x 9 per page)
YEAR = "2026"  # Mike's rule (2026-10-22): the board shows THIS YEAR only.
               # Counts, rotation and totals all come from births dated YEAR.

LOGO_URL = "logo.png"  # real Baby Central logo, shipped in this repo

def main():
    with open(os.path.join(HIDDEN, "all_births.json")) as f:
        all_births = json.load(f)

    # Scope the board to YEAR only (Mike's rule, 2026-10-22). Only dated
    # entries can be assigned to a year; undated sheet entries are excluded.
    scoped = [b for b in all_births if (b['date'] or '').startswith(YEAR)]

    # Merge staff-approved birth babies (dedupe by parents' names vs the
    # Dimples list for this year, so a baby on both lists shows once).
    seen = {norm_names(b['names']) for b in scoped}
    for b in fetch_approved_babies():
        if (b.get('date') or '').startswith(YEAR) and norm_names(b.get('names')) not in seen:
            scoped.append({'names': b['names'], 'gender': b['gender'],
                           'date': b['date'], 'post_id': 'birth-form'})
            seen.add(norm_names(b['names']))

    # Order by date, newest first (Mike's rule, 2026-10-22). Same-date
    # entries keep their sheet order.
    ordered = sorted(
        enumerate(scoped),
        key=lambda t: (t[1]['date'] or '', -t[0]),
        reverse=True,
    )
    ordered = [b for _, b in ordered]
    recent = ordered[:COUNT]
    boys = sum(1 for b in scoped if b['gender'] in ('Boy', 'Twin Boys'))
    girls = sum(1 for b in scoped if b['gender'] in ('Girl', 'Twin Girls', 'Twins Boy and Girl', 'Twins'))

    # Build JS data array - use double quotes for JS strings, escape properly
    js_items = []
    for b in recent:
        names = b['names'].replace('\\', '\\\\').replace('"', '\\"').replace('&amp;', '&')
        date_str = ''
        if b['date']:
            y, m, d = b['date'].split('-')
            date_str = f"{int(m):02d}/{int(d):02d}/{y}"
        is_boy = b['gender'] in ('Boy', 'Twin Boys')
        if b['gender'] == 'Twins Boy and Girl':
            label = "Twins! Boy & Girl"
        elif b['gender'] == 'Twin Girls':
            label = "Twin Girls!"
        elif b['gender'] == 'Twin Boys':
            label = "Twin Boys!"
        elif b['gender'] == 'Twins':
            label = "Twins!"
        elif is_boy:
            label = "It's a Boy!"
        else:
            label = "It's a Girl!"
        cls = 'boy' if is_boy else ('twins' if b['gender'] in ('Twins Boy and Girl', 'Twins') else 'girl')
        label = label.replace("'", "\\'")
        js_items.append(
            f'{{names:"{names}",label:"{label}",date:"{date_str}",iso:"{b["date"] or ""}",boy:{str(is_boy).lower()},cls:"{cls}"}}'
        )
    js_data = ",\n".join(js_items)
    # Normalized names already counted (Dimples + merged) so the live
    # in-page feed merge never double-counts or double-shows a baby.
    scoped_names_js = json.dumps(sorted(seen))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Baby Central Babies</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:Arial,Helvetica,sans-serif;color:#333;min-height:100vh;
 background:repeating-linear-gradient(90deg,#f06eb4 0 90px,#a0d0f0 90px 180px,#b0e090 180px 270px,#f2d06b 270px 360px);
 display:flex;align-items:stretch;justify-content:center;padding:26px}}
.panel{{background:#fff;border-radius:28px;flex:1;max-width:1500px;display:flex;flex-direction:column;align-items:center;
 padding:30px 44px 22px;box-shadow:0 18px 50px rgba(0,0,0,.25)}}
.header{{display:flex;align-items:center;justify-content:center;gap:34px}}
.header img{{height:92px;border-radius:16px}}
.yr{{color:#d63384;font-size:30px;font-weight:bold;text-align:center;letter-spacing:6px}}
h1{{color:#402050;font-size:52px;text-align:center;line-height:1.05}}
.sub{{color:#666;font-size:19px;text-align:center;margin-top:8px}}
.stripebar{{height:14px;width:100%;border-radius:7px;margin:20px 0 16px;
 background:linear-gradient(90deg,#f06eb4 0 25%,#a0d0f0 25% 50%,#b0e090 50% 75%,#f2d06b 75% 100%)}}
.counts{{font-size:27px;font-weight:bold;margin-bottom:18px}}
.counts .b{{color:#2a80b8}}.counts .g{{color:#d63384}}
#grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;width:100%;transition:opacity .5s}}
.card{{position:relative;border-radius:18px;padding:30px 14px 20px;text-align:center;overflow:hidden;
 box-shadow:0 6px 18px rgba(0,0,0,.10);min-height:150px;display:flex;flex-direction:column;justify-content:center}}
.card:before{{content:"";position:absolute;top:0;left:0;right:0;height:12px}}
.card.c0:before{{background:#f06eb4}}.card.c1:before{{background:#7cc0ff}}
.card.c2:before{{background:#8fd16a}}.card.c3:before{{background:#f2d06b}}
.card.boy{{background:#e3f1ff;border:3px solid #7cc0ff}}
.card.girl{{background:#ffe6f2;border:3px solid #ff9ec7}}
.card.twins{{background:linear-gradient(135deg,#e3f1ff 50%,#ffe6f2 50%);border:3px solid #b48ce0}}
.card.twins .label{{color:#8e5bb5}}
.card .names{{font-size:23px;font-weight:bold;color:#402050;margin-bottom:7px}}
.card .label{{font-size:20px;font-weight:bold}}
.card.boy .label{{color:#2a80b8}}.card.girl .label{{color:#d63384}}
.card .date{{color:#888;font-size:17px;margin-top:9px;letter-spacing:1px}}
#counter{{color:#aaa;font-size:16px;margin-top:18px}}
.footer{{color:#999;font-size:15px;margin-top:8px}}
</style>
</head>
<body>
<div class="panel">
<div class="header">
<img src="{LOGO_URL}" alt="Baby Central">
<div><div class="yr">{YEAR}</div><h1>Baby Central Babies</h1><p class="sub">Celebrating the newest arrivals from our Baby Central family.<br>Mazel Tov to all the proud parents!</p></div>
<img src="{LOGO_URL}" alt="Baby Central">
</div>
<div class="stripebar"></div>
<div class="counts"><span class="b">&hearts; <span id="boysN">{boys}</span> Boys</span> &nbsp;|&nbsp; <span class="g">&hearts; <span id="girlsN">{girls}</span> Girls</span></div>
<div id="grid"></div>
<div id="counter"></div>
<div class="footer" id="foot">Showing the {len(recent)} most recent of {len(scoped)} total arrivals in {YEAR} &bull; Updated twice daily</div>
</div>
<script>
var births=[{js_data}];
var baseBoys={boys},baseGirls={girls},baseTotal={len(scoped)},YEAR="{YEAR}";
var seenNames={{}},liveBoys=0,liveGirls=0,liveAdded=0;{scoped_names_js}.forEach(function(n){{seenNames[n]=1;}});
var PER_PAGE=9;
var page=0;
var pages=Math.ceil(births.length/PER_PAGE);
function show(){{
  var g=document.getElementById('grid');
  g.style.opacity=0;
  setTimeout(function(){{
    var html='';
    for(var k=0;k<PER_PAGE;k++){{
      var b=births[(page*PER_PAGE+k)%births.length];
      html+='<div class="card '+(b.cls||(b.boy?'boy':'girl'))+' c'+(k%4)+'"><div class="names">'+b.names+'</div><div class="label">'+b.label+'</div><div class="date">'+b.date+'</div></div>';
    }}
    g.innerHTML=html;
    document.getElementById('counter').textContent='Page '+(page+1)+' of '+pages;
    g.style.opacity=1;
  }},400);
  page=(page+1)%pages;
}}
show();setInterval(show,10000);
// Babies TV live merge: staff tap Show on TV -> baby joins this board
// within a minute, no waiting for the twice-daily Dimples rebuild.
function escH(s){{return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}}
function normN(s){{return String(s||'').toLowerCase().replace(/[^a-z0-9]+/g,'');}}
function refreshApproved(){{
  fetch("{TV_FEED}",{{method:"POST",headers:{{"Content-Type":"application/json"}},
    body:JSON.stringify({{action:"tv-babies"}})}})
  .then(function(r){{return r.json();}}).then(function(d){{
    var add=[],bN=0,gN=0;
    (d.babies||[]).forEach(function(b){{
      if(!b.date||b.date.indexOf(YEAR)!==0||seenNames[normN(b.names)])return;
      seenNames[normN(b.names)]=1;
      var p=b.date.split('-'),isBoy=(b.gender==='Boy'||b.gender==='Twin Boys');
      var label=b.gender==='Twins Boy and Girl'?'Twins! Boy & Girl'
        :b.gender==='Twin Girls'?'Twin Girls!':b.gender==='Twin Boys'?'Twin Boys!'
        :b.gender==='Twins'?'Twins!':isBoy?"It's a Boy!":"It's a Girl!";
      var cls=isBoy?'boy':(b.gender==='Twins Boy and Girl'||b.gender==='Twins')?'twins':'girl';
      if(isBoy)bN++;else gN++;
      add.push({{names:escH(b.names),label:label,date:p[1]+'/'+p[2]+'/'+p[0],
        iso:b.date,boy:isBoy,cls:cls}});
    }});
    if(!add.length)return;
    births=births.concat(add).sort(function(a,b){{return (b.iso||'')<(a.iso||'')?-1:1;}}).slice(0,27);
    pages=Math.ceil(births.length/PER_PAGE);page=0;
    liveBoys+=bN;liveGirls+=gN;liveAdded+=add.length;
    document.getElementById('boysN').textContent=baseBoys+liveBoys;
    document.getElementById('girlsN').textContent=baseGirls+liveGirls;
    document.getElementById('foot').textContent='Showing the '+births.length+
      ' most recent of '+(baseTotal+liveAdded)+' total arrivals in '+YEAR+' • Updated twice daily';
    show();
  }}).catch(function(){{}});
}}
refreshApproved();setInterval(refreshApproved,60000);
setTimeout(function(){{location.replace(location.pathname+'?v='+Date.now());}},900000);
</script>
</body>
</html>"""

    out = os.path.join(TV_SITE, "index.html")
    with open(out, 'w') as f:
        f.write(html)
    print(f"Generated TV index.html: {len(html)} chars, {len(recent)} births in rotation")

if __name__ == "__main__":
    main()
