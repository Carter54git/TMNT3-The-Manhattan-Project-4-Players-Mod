from report29 import *
import gallery29
dest=folder/'FourScore-release'
dest.mkdir(exist_ok=True)
gallery29.out=dest
gallery29.folder=folder
gallery29.gallery()
f=dest/'TMNT-NES-alpha2.html'
names={'TMNT-III-4P-'+label+'-alpha2.nes':Path('r29-'+ed+'.nes') for label,ed in [('RU','ru'),('USA','us')]}
sha=''
for name,path in names.items():
 shutil.copyfile(path,dest/name)
 sha+=hashlib.sha256(path.read_bytes()).hexdigest()+'  '+name+'\n'
doc=f.read_text('utf8').replace('Alpha 2','Alpha 2 • Four Score').replace('</html>','<h2>SHA-256</h2><pre style="overflow:auto">'+sha+'</pre></html>')
assert doc.count('<img ')==68
for path in [f,folder/f.name]:path.write_text(doc,'utf8')
z=dest/'TMNT-III-4P-NES-alpha2.zip'
with zipfile.ZipFile(z,'w',8) as a:
 for name in names:a.write(dest/name,name)
 a.write(f,f.name)
 a.writestr('SHA256.txt',sha)
 a.writestr('README.txt','Enable NES Four Score for 3 or 4 players. Map each controller separately. Start from power-on. For 2 players no adapter is required. Build with Python and py65 using original files under roms/ru and roms/us. Test with FCEUmm x64 under fce21/, Pillow, campaign.py then validate.py. Bots refill lives.')
 for name in ['build.py','run29.py','campaign.py','audit29.py','report29.py','gallery29.py','validate.py','credits.py','hudcheck.py','endings.py','beach.py','pack.py','battle.py','roster.py','requirements.txt','sprite_test.py','sprite_stats.py','sprite_test.lua','fceux23.lua']:a.write(name,'src/'+name)
 a.write('README.md','src/README.md')
 a.write('docs/team.png','src/docs/team.png')
 a.write('docs/sprites.md','src/docs/sprites.md')
 a.write('docs/fceux.md','src/docs/fceux.md')
 for image in Path('docs/fceux').glob('*.png'):a.write(image,'src/'+image.as_posix())
 for t in tags:
  a.write('run29'+t+'/events','tests/'+t+'.log')
  for prefix in ['pad','proof']:a.write(prefix+t+'.txt','tests/'+prefix+t+'.txt')
assert zipfile.ZipFile(z).testzip()==None
print(sha)
