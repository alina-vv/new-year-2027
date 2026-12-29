from pathlib import Path
from PIL import Image
from skimage import data
import xml.etree.ElementTree as ET
import io,json,base64,math
out=Path(__file__).parent
import os
icons=Path(os.environ.get('FONT_AWESOME_SOLID', str(out/'node_modules/@fortawesome/fontawesome-free/svgs/solid')))
A={}
def uri(s,typ='image/svg+xml'):
 if isinstance(s,str): s=s.encode()
 return 'data:'+typ+';base64,'+base64.b64encode(s).decode()
def icon(name,x,y,w,h,col='#634f3c',rotate=0):
 p=icons/({'fly':'bug','person-dress':'female','person-walking':'walking','square-root-variable':'square-root-alt','apple-whole':'apple-alt','ear-listen':'assistive-listening-systems','people-group':'users','computer-mouse':'mouse','earth-europe':'globe-europe','hand-holding':'hand-holding'}.get(name,name)+'.svg') if not (icons/(name+'.svg')).exists() else icons/(name+'.svg'); r=ET.parse(p).getroot(); vb=r.attrib['viewBox']; body=''.join(f'<path d="{e.attrib["d"]}" fill="{col}"/>' for e in r.iter() if 'd' in e.attrib)
 return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb}" transform="rotate({rotate} {x+w/2} {y+h/2})">{body}</svg>'
def svg(body,w=800,h=480):
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><defs><pattern id="p" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0" stroke="#5a4932" stroke-opacity=".045"/></pattern><radialGradient id="paper"><stop stop-color="#f1e5ca"/><stop offset="1" stop-color="#dac49c"/></radialGradient></defs><rect width="100%" height="100%" fill="url(#paper)"/><rect width="100%" height="100%" fill="url(#p)"/><rect x="8" y="8" width="{w-16}" height="{h-16}" rx="3" stroke="#a68b60" fill="none"/>{body}</svg>'
def put(k,b,w=800,h=480): A[k]=uri(svg(b,w,h))
def text(x,y,t,size=32):return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="middle" font-family="Georgia,serif" fill="#5a4836">{t}</text>'
def path(d,stroke='#715a40',width=4,fill='none'):return f'<path d="{d}" stroke="{stroke}" stroke-width="{width}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round"/>'
def rect(x,y,w,h,fill='#aa875e',stroke='#705337'):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="3" rx="3"/>'
def circle(x,y,r,fill='#d4b887',stroke='#705337'):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="3"/>'
# Macro images: real crops of bundled scikit-image sample photos.
macros=[('coffee',(209,66,365,153),'Чашка кофе'),('camera',(238,157,302,221),'Фотоаппарат на штативе'),('coins',(152,82,201,131),'Монеты'),('astronaut',(105,300,207,390),'Нашивка на скафандре'),('chelsea',(172,74,231,128),'Глаз кошки'),('rocket',(305,180,333,282),'Ракета'),('brick',(170,190,342,330),'Кирпичная кладка'),('grass',(180,170,335,310),'Трава')]
for i,(n,box,answer) in enumerate(macros):
 im=Image.fromarray(getattr(data,n)()).convert('RGB')
 for suffix,im2 in [('q',im.crop(box)),('a',im)]:
  im2.thumbnail((900,700)); b=io.BytesIO(); im2.save(b,format='JPEG',quality=90);A[f'm{i}{suffix}']=uri(b.getvalue(),'image/jpeg')
# Literal illustrated idioms: vector vignettes.
put('p0',icon('cat',325,75,200,205,'#75543f')+path('M270 205 Q235 255 255 405 Q400 455 550 405 Q575 275 530 205 L490 220 Q400 245 310 220Z',fill='#b49768')+path('M265 218Q400 240 537 218 M275 230Q400 250 530 230',width=7)+path('M310 255L300 385 M510 255L520 385',width=2))
put('p1','<g transform="translate(165 205)" stroke="#634b34" stroke-width="4"><ellipse cx="-35" cy="-25" rx="38" ry="57" transform="rotate(-40 -35 -25)" fill="#c1c0a5"/><ellipse cx="35" cy="-25" rx="38" ry="57" transform="rotate(40 35 -25)" fill="#c1c0a5"/><ellipse cy="20" rx="24" ry="46" fill="#654b34"/><circle cy="-27" r="21" fill="#654b34"/><path d="M-13 3L-57 34M13 3L57 34M-13 27L-50 68M13 27L50 68" fill="none"/></g>'+icon('arrow-right',310,180,110,65,'#9f7b49')+ '<g transform="translate(485 95)"><ellipse cx="115" cy="115" rx="112" ry="77" fill="#9a8465" stroke="#634d36" stroke-width="5"/><circle cx="217" cy="118" r="57" fill="#9a8465" stroke="#634d36" stroke-width="5"/><ellipse cx="190" cy="105" rx="40" ry="55" fill="#b4a083" stroke="#634d36" stroke-width="4"/><path d="M245 140Q272 180 252 234Q233 253 218 232" fill="none" stroke="#9a8465" stroke-width="27" stroke-linecap="round"/><path d="M40 168V239H72V168M140 174V239H172V174" fill="#9a8465" stroke="#634d36" stroke-width="5"/><circle cx="233" cy="106" r="5" fill="#493729"/></g>')
put('p2',icon('dog',270,55,245,220,'#765840')+rect(115,294,570,95,'#a78950')+''.join(path(f'M{x} 300l{(x%31)-15} -{25+x%34}',stroke='#96733f',width=3) for x in range(125,680,12))+icon('cow',560,190,150,145,'#8e775b'))
put('p3',icon('tree',190,42,360,350,'#66704d')+icon('apple-whole',310,104,50,54,'#9c4639')+icon('apple-whole',420,210,46,50,'#9c4639')+icon('apple-whole',430,365,63,65,'#9c4639')+path('M100 435H700',width=3))
put('p4',icon('ear-listen',125,95,250,280,'#9c7653')+''.join(path(f'M{480+i*9} 90 Q{390+i*12} 160 {470+i*8} 245 Q{500+i*4} 315 {275+i*5} 310',stroke='#af8543',width=6) for i in range(8)))
put('p5',icon('fish',370,260,185,115,'#61767a')+path('M110 310Q180 292 250 310T390 310T530 310T690 310 M110 365Q180 347 250 365T390 365T530 365T690 365',stroke='#819298',width=4)+icon('person',70,95,135,210,'#755b44')+path('M185 145Q410 10 530 120L530 250Q530 280 510 280',width=5))
put('p6',icon('bird',200,155,145,125,'#627c83') if (icons/'bird.svg').exists() else icon('crow',200,155,145,125,'#627c83'))
# Replace p6 with literal comparison of small bird in hand and distant large bird.
put('p6',icon('hand-holding',85,245,310,150,'#a47d57')+icon('crow',185,145,145,130,'#566e73')+icon('crow',535,55,170,140,'#8e947e',-18)+path('M460 195Q510 155 555 180',stroke='#a78d65',width=2))
# Four images / one word: custom icon cards and context for homonyms.
sets=[(['key','water','music','wrench'],'Ключ'),(['tree','tooth','square-root-variable','seedling'],'Корень'),(['water','radio','wind','people-group'],'Волна'),(['shirt','water','fire-extinguisher','person-dress'],'Рукав'),(['chess-knight','shapes','person','chart-line'],'Фигура'),(['clock','bullseye','atom','earth-europe'],'Центр'),(['computer-mouse','cheese','cat','keyboard'],'Мышь'),(['crown','tooth','sun','chess-king'],'Корона')]
# Some abstract clues benefit from bespoke drawings.
for j,(items,ans) in enumerate(sets):
 for k,n in enumerate(items):
  if j==0 and k==1: b=path('M45 165Q110 75 180 165T335 165 M45 190Q110 100 180 190T335 190',stroke='#62828b',width=7)+path('M185 35L120 150H250Z',fill='#9b9a76')+path('M185 77V145',stroke='#648b99',width=9)
  elif j==1 and k in (0,3): b=icon(n,125,30,140,135,'#68764d')+''.join(path(f'M190 158Q{100+i*35} 180 {65+i*51} 235',width=4) for i in range(6))
  elif j==2 and k==2: b= ''.join(path(f'M30 {80+i*40}Q90 {25+i*40} 150 {80+i*40}T270 {80+i*40}T380 {80+i*40}',stroke='#94734d',width=5) for i in range(3))
  elif j==2 and k==3: b=''.join(icon('person',20+i*73,80+(i%3)*(-15),60,155,'#6b654e', (i-2)*8) for i in range(5))
  elif j==3 and k==1: b=path('M145 15Q270 75 145 140T145 245 M230 15Q355 75 230 140T230 245',stroke='#65838e',width=25)+path('M190 110Q270 130 340 70',stroke='#65838e',width=17)
  elif j==3 and k==2: b=icon('fire-extinguisher',35,25,130,205,'#9b5542')+path('M150 48Q345 35 330 170L285 215',width=13)+path('M285 215l40 20',stroke='#61808a',width=7)
  elif j==3 and k==3: b=icon('shirt',70,28,250,205,'#78684c')+circle(101,90,40,'none','#9f4f3b')
  elif j==7 and k==2: b=icon('sun',80,20,230,230,'#ad8943')+circle(195,135,62,'#e7d7ad')
  elif j==7 and k==1: b=icon('tooth',120,35,145,200,'#8e7b61')+path('M130 80Q190 20 255 80L250 115H130Z',fill='#ba9356')
  else: b=icon(n,75,24,240,215,['#795b40','#667d77','#85734f','#8b6958'][k])
  put(f'f{j}_{k}',b,390,265)
# Deliberately impossible scenes, each with four clearly specified anomalies.
# 1: laboratory, flask suspended, clock invalid, upward falling droplets, flame below candle
b=rect(40,335,720,20,'#8d6b47')+rect(65,355,30,85)+rect(705,355,30,85)+circle(400,105,62,'#e9d8b2')+text(400,115,'13:75',30)+icon('flask',107,55,130,155,'#6c8880')+path('M280 200L320 280H240Z',fill='#9d8664')+rect(274,280,12,55)+circle(280,170,9,'#6d9aa5')+circle(280,132,6,'#6d9aa5')+circle(280,104,4,'#6d9aa5')+path('M315 185V95 M300 110L315 95 330 110',stroke='#6d9aa5',width=5)+rect(510,190,48,87,'#d8bb80')+path('M534 277Q505 310 534 325Q562 305 534 277Z',fill='#ab6337')+icon('book',620,235,100,90,'#8f7255')
put('a0',b)
# 2: room, snow indoors, upside down chair, plant hanging roots-up from ceiling, fish in lamp
b=rect(40,45,720,360,'#e3cfa6')+rect(65,65,230,180,'#a5b4ad')+path('M180 65V245 M65 155H295',width=7)+icon('sun',130,95,85,85,'#b39750')+rect(515,70,150,220,'#c6ab7f')+path('M515 70L665 290 M665 70L515 290',stroke='#8d7555',width=2)+icon('chair',330,255,145,130,'#8b6b47',180)+icon('seedling',380,45,100,120,'#61774c',180)+path('M410 45V20 M450 45V20')+path('M640 40V120L575 220H705L640 120',fill='#b7aa84')+icon('fish',605,155,70,45,'#6b8792')+''.join(icon('snowflake',x,y,25,25,'#879b9c') for x,y in [(315,85),(485,160),(340,185),(540,320),(130,280),(260,320)])
put('a1',b)
# 3: street, sun at midnight, wheel square, inverted sign, water uphill
b=rect(35,35,730,410,'#b6b7a0')+icon('sun',620,55,105,105,'#b48c42')+rect(80,115,215,245,'#b79c71')+path('M65 115L187 50L310 115Z',fill='#8f7351')+rect(140,220,80,140,'#84664d')+circle(185,165,35,'#e6d7b8')+text(185,173,'00:00',22)+path('M35 370H765',width=6)+rect(375,270,240,70,'#9e7051')+path('M415 270L460 215H555L590 270Z',fill='#7e8e82')+rect(406,324,48,48,'#554b41')+circle(570,349,25,'#554b41')+path('M330 370Q380 330 335 295T345 200',stroke='#7195a0',width=13)+path('M345 212V170 M330 185L345 170 360 185',stroke='#7195a0',width=6)+icon('person-walking',690,260,58,110,'#705b42',180)
put('a2',b)
content={'macro':[[f'm{i}q',f'm{i}a',a] for i,(_,_,a) in enumerate(macros)],'proverbs':[[f'p{i}',a] for i,a in enumerate(['Кот в мешке','Делать из мухи слона','Собака на сене','Яблоко от яблони недалеко падает','Вешать лапшу на уши','Без труда не вытащишь и рыбку из пруда','Лучше синица в руках, чем журавль в небе'])],'four':[[[f'f{j}_{k}' for k in range(4)],a] for j,(_,a) in enumerate(sets)],'anomalies':[['a0','Четыре аномалии','Часы показывают 13:75; колба висит без опоры; капли движутся вверх; пламя расположено под свечой.'],['a1','Четыре аномалии','Снег в комнате; стул перевёрнут; растение растёт вниз от потолка; рыба находится внутри абажура.'],['a2','Четыре аномалии','Яркое солнце при времени 00:00; у машины квадратное колесо; вода движется вверх; прохожий перевёрнут.']]}
(out/'assets.js').write_text('const ART = '+json.dumps(A,ensure_ascii=False,separators=(',',':'))+';\nconst VISUALS = '+json.dumps(content,ensure_ascii=False)+';\n',encoding='utf-8')
