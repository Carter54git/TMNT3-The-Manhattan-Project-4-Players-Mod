from report29 import *
from base64 import b64encode
import html
def picture(tag,suffix=''):
 f=Path('check29-'+tag+suffix+'.png')
 assert f.is_file(),f
 return '<img width="256" height="240" alt="'+tag+suffix+'" src="data:image/png;base64,'+b64encode(f.read_bytes()).decode()+'">'
def gallery():
 doc="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>TMNT III • Проверка ROM</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:24px;max-width:1240px;background:#10121b;color:#f0f3ff;font:16px/1.55 system-ui}h1,h2,th,strong{font-family:monospace;text-transform:uppercase}h1{font-size:clamp(22px,4vw,36px);color:#aff137;margin:4px 0}h2{font-size:18px;border-top:2px solid #57617d;padding-top:16px;margin-top:30px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}figure{margin:0;background:#06070b;border:1px solid #505d78}img{display:block;width:100%;height:auto;image-rendering:pixelated}figcaption{text-align:center;padding:6px;color:#ffdc68;font:14px monospace}p{max-width:88ch}table{border-collapse:collapse;width:100%;font-size:15px}th,td{text-align:left;padding:8px 6px;border-bottom:1px solid #444d61}th{color:#ffdc68}strong{color:#aff137}nav{display:flex;flex-wrap:wrap;gap:6px}a{color:#ecf2ff;padding:4px 9px;border:1px solid #727f9a;text-decoration:none}a:hover{background:#374671}@media(max-width:780px){.grid{grid-template-columns:repeat(2,1fr)}body{padding:10px}table{font-size:12px}}
</style>
<h1>TMNT III • Alpha 2</h1><strong>NES / FOUR SCORE / FCEUmm</strong>
<p>Четыре прохода от стартового меню до финала. Бот пополнял запас жизней и пропускал диалоги кнопкой Start. В эмуляторе снят лимит спрайтов на строку. На обычной NES части персонажей могут исчезать при пересечении.</p>
<table><tr><th>ROM</th><th>Игроков</th><th>Бои</th><th>Переходы</th><th>Кадры до финала</th></tr>"""
 for t in tags:
  ds=list(rows(t))
  assert ds[-1][1]==15
  doc+=f'<tr><td>{t[:2].upper()}</td><td>{t[-1]}</td><td>13 / 13</td><td>15 / 15</td><td>{ds[-1][0]:,}</td></tr>'
 doc+='</table><p>Кадры получены из сохранений эмулятора. В боях показаны разные моменты, в том числе появление босса. Шестой босс встречается дважды.</p><nav>'+''.join(f'<a href="#f{i}">{i:02}</a>'for i in range(1,14))+'<a href="#end">Финал</a></nav>'
 def grid(suffix):
  return '<div class="grid">'+''.join('<figure>'+picture(t,suffix)+'<figcaption>'+t[:2].upper()+' • '+t[-1]+'P</figcaption></figure>'for t in tags)+'</div>'
 doc+='<h2>Проверка состава после потери жизней</h2><p>Каждые 12 кадров активной игры бот сверял персонажа каждого игрока с начальным выбором. В журнале указано число проверок и пополнений запаса жизней.</p>'
 for tag in tags:
  line=Path('run29'+tag,'events').read_text().splitlines()[-1]
  assert line.startswith('roster')
  doc+='<p><strong>'+tag.upper()+'</strong> '+html.escape(line)+'</p>'
 doc+='<h2>Пляж • Портреты и здоровье</h2>'+grid('')
 doc+='<h2>Бой • Пляж</h2>'+grid('-5000')
 for i,(l,b)in enumerate(expected,1):
  doc+=f'<h2 id="f{i}">Бой {i:02} • Секция {l:02} • Босс {b:02}</h2>'+grid('-section%02d-boss%02d'%(l,b))
 doc+='<h2 id="end">Финал</h2>'+grid('-end5000')+'<h2>Konami</h2>'+grid('-end8000')+'</html>'
 f=out/'TMNT-NES-alpha2.html'
 f.write_text(doc,'utf8')

if __name__=='__main__':gallery()
