"""Render an honest, captioned pilot montage and an editable ten-slide pitch.

Optional authoring tools live in .cp5_tools; they are not application dependencies.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'.cp5_tools'))
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
import imageio_ffmpeg

OUT = ROOT/'presentation'
RUN = sorted((ROOT/'outputs/web').glob('*/plans.json'), key=lambda p:p.stat().st_mtime)[-1].parent
report = json.loads((RUN/'report.json').read_text(encoding='utf8'))
plans = json.loads((RUN/'plans.json').read_text(encoding='utf8'))
assert report['device']=='cuda' and plans['candidate_count']>=3
rgb, overlay = RUN/'rgb.png', RUN/'overlay.png'
screenshot = OUT/'real_demo_full.png'
assert screenshot.is_file()

DARK=(16,43,37); GREEN=(45,114,80); LIME=(169,223,128)
PAPER=(247,250,246); TEXT=(34,53,43); MUTED=(96,116,103)
FONT=r'C:\Windows\Fonts\segoeui.ttf'
BOLD=r'C:\Windows\Fonts\segoeuib.ttf'


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def wrap(draw, content, f, max_width):
    words=content.split(); lines=[]; line=''
    for word in words:
        proposal=(line+' '+word).strip()
        if draw.textbbox((0,0),proposal,font=f)[2]>max_width and line:
            lines.append(line);line=word
        else:line=proposal
    if line:lines.append(line)
    return lines


def cover_image(canvas, source, box, focus_y=.5):
    image=Image.open(source).convert('RGB')
    image=ImageOps.fit(image,(box[2]-box[0],box[3]-box[1]),method=Image.Resampling.LANCZOS,
                       centering=(.5,focus_y))
    canvas.paste(image,box[:2])


def make_video():
    frames_dir=OUT/'video_frames'
    frames_dir.mkdir(exist_ok=True)
    scenes=[
        ('GölgeKoridor','Nerede yeşil altyapı müdahalesi incelenmeli?',rgb),
        ('Gerçek kırsal pilot','Konarı Köyü, Karabük · 17 Mayıs 2021 izinli ortofoto',rgb),
        ('Ön eğitimli yapay zekâ','SegFormer, seçilen koordinatlı görüntüyü sınıflandırır',overlay),
        ('Ağaç ve yol sınıfları','Mask tahmini; sıcaklık ve gerçek gölge ölçümü değil',overlay),
        ('Gerçek OSM yolları','Yol eksenleriyle ağaç örtüsü ihtiyacı vekili',screenshot),
        ('Yaya koridoru sınırı','10 m tampon; kaldırım ve yaya sayısı bilinmiyor',screenshot),
        ('Yağmur suyu senaryosu','20 mm × eşsiz sert yüzey × 0,8 = teorik litre',screenshot),
        ('Koşullu tür alternatifleri','Gürgen, saçlı meşe, gümüşi ıhlamur · saha incelemesi',screenshot),
        ('Eşit adetli iki plan','Azami gölge ve dengeli plan · üçer görsel aday',screenshot),
        ('Gerçek kazanım iddiası yok','Hacimler yönlendirilebilir potansiyel; su tutulmadı',screenshot),
        ('Saha doğrulaması','Mülkiyet, drenaj, kök alanı ve altyapı · SDG 11, 13, 15',rgb),
    ]
    for index,(title,body,source) in enumerate(scenes):
        im=Image.new('RGB',(1280,720),DARK)
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((44,32,1236,688),radius=24,fill=PAPER)
        cover_image(im,source,(650,60,1200,635),.88 if index in (7,8,9) else .5)
        d=ImageDraw.Draw(im)
        d.rectangle((80,100,125,106),fill=LIME)
        d.text((80,132),title,font=font(47,True),fill=TEXT)
        lines=wrap(d,body,font(30),525)
        for j,line in enumerate(lines):d.text((80,230+j*46),line,font=font(30),fill=TEXT)
        d.text((80,604),'GölgeKoridor  |  Karabük Konarı Köyü pilotu',font=font(18),fill=MUTED)
        d.text((80,647),f'{index+1:02d} / 11   •   Gerçek ekran / senaryo ayrımı',font=font(16),fill=MUTED)
        im.save(frames_dir/f'{index:02d}.png')
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    frame_list=frames_dir/'frames.txt'
    frame_list.write_text(''.join(f"file '{(frames_dir/f'{i:02d}.png').as_posix()}'\nduration 5\n" for i in range(len(scenes)))+
                          f"file '{(frames_dir/'10.png').as_posix()}'\n",encoding='utf8')
    output=OUT/'GolgeKoridor_55s.mp4'
    subprocess.run([ffmpeg,'-y','-f','concat','-safe','0','-i',str(frame_list),'-t','55', '-vf','fps=12,format=yuv420p',
                    '-c:v','libx264','-preset','veryfast','-crf','25','-movflags','+faststart',str(output)],
                   check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    print('video',output,output.stat().st_size)


def rgbc(value):return RGBColor(*value)


def add_text(slide,text,x,y,w,h,size=20,color=TEXT,bold=False):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=box.text_frame;tf.word_wrap=True
    tf.margin_left=Inches(.03);tf.margin_right=Inches(.03)
    p=tf.paragraphs[0];p.text=text;p.font.name='Segoe UI';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=rgbc(color)
    return box


def add_rect(slide,x,y,w,h,fill,round=False):
    shape=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if round else MSO_SHAPE.RECTANGLE,
                                Inches(x),Inches(y),Inches(w),Inches(h))
    shape.fill.solid();shape.fill.fore_color.rgb=rgbc(fill);shape.line.fill.background();return shape


def add_image(slide,path,x,y,w,h,focus_y=.5):
    # Crop within the PowerPoint picture frame; source image bytes remain intact.
    with Image.open(path) as im: iw,ih=im.size
    ratio=(iw/ih)/(w/h)
    pic=slide.shapes.add_picture(str(path),Inches(x),Inches(y),width=Inches(w),height=Inches(h))
    if ratio>1:
        margin=(1-1/ratio)/2;pic.crop_left=margin;pic.crop_right=margin
    else:
        leftover=(1-ratio);pic.crop_top=leftover*focus_y;pic.crop_bottom=leftover*(1-focus_y)


def make_slide(pres,title,number,source,subtitle=''):
    slide=pres.slides.add_slide(pres.slide_layouts[6]);slide.background.fill.solid();slide.background.fill.fore_color.rgb=rgbc(PAPER)
    add_rect(slide,0,0,13.333,.13,GREEN)
    add_text(slide,title,.65,.42,12,0.67,30,TEXT,True)
    if subtitle:add_text(slide,subtitle,.67,1.18,11.8,.66,16,MUTED)
    add_rect(slide,.65,6.92,12.03,.015,(210,224,213))
    add_text(slide,f'GölgeKoridor  |  {source}',.67,6.97,11.9,.29,9,MUTED)
    add_text(slide,str(number),12.28,6.97,.4,.28,9,MUTED)
    return slide


def make_deck():
    prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
    # 1 — cover, real licensed pilot imagery.
    s=prs.slides.add_slide(prs.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=rgbc(DARK)
    add_image(s,rgb,6.3,0,7.033,7.5)
    add_rect(s,0,0,6.5,7.5,DARK)
    add_text(s,'GÖLGEKORİDOR',.8,1.5,5.2,1.0,39,(245,252,239),True)
    add_text(s,'Yapay zekâ ile yeşil altyapı için koşullu karar desteği',.82,2.8,4.9,1.7,25,(211,236,210))
    add_text(s,'Karabük Konarı Köyü kırsal pilotu  |  12 Aralık 2026',.83,6.32,5.2,.55,13,(196,217,199))
    # 2 — problem.
    s=make_slide(prs,'Yaya yollarında gölge ve yağmur suyu birlikte düşünülmeli',2,'Sorun tanımı')
    add_text(s,'Gölgesiz koridorlar',.8,2.1,3.5,.6,23,GREEN,True)
    add_text(s,'Ağaç örtüsü kopuk olduğunda yaya güzergâhının hangi bölümünün inceleneceği belirsiz kalır.',.8,2.78,3.5,2.1,20)
    add_text(s,'Kaybolan yüzey akışı',4.92,2.1,3.55,.6,23,GREEN,True)
    add_text(s,'Yağmur, yol ve yapı yüzeylerinden akar. Toplama noktaları saha drenajına bağlıdır.',4.92,2.78,3.45,2.1,20)
    add_text(s,'Sınırlı kaynak',9.03,2.1,3.4,.6,23,GREEN,True)
    add_text(s,'Müdahale adedi sabitken adayları aynı varsayımla karşılaştırmak gerekir.',9.03,2.78,3.35,2.1,20)
    # 3 — novelty and constraints.
    s=make_slide(prs,'Bir haritada AI, gerçek yol ve koşullu su senaryosu',3,'Çalışan prototip',
                 'Uydu segmentasyonunu icat etmiyoruz; çıktıları aynı karar akışına bağlıyoruz')
    for i,(name,desc) in enumerate([('01  Görüntü','İzinli ortofoto ve ön eğitimli sınıf maskesi'),
                                     ('02  Koridor','OSM yol ekseni ve Tree oranı vekili'),
                                     ('03  Plan','Yağış, üç tür alternatifi, eşit aday adedi')]):
        y=2.25+i*1.36;add_rect(s,.88,y,11.6,1.08,(226,239,226),True)
        add_text(s,name,1.17,y+.2,2.7,.5,21,GREEN,True);add_text(s,desc,3.75,y+.21,8.2,.5,20)
    # 4 — user flow.
    s=make_slide(prs,'Gerçek görüntü seçilir, maske ve yol önceliği hesaplanır',4,'Uygulama akışı')
    add_image(s,rgb,.8,1.8,4.35,4.5);add_image(s,overlay,5.5,1.8,4.35,4.5)
    add_text(s,'Ortofoto',1.0,6.36,2,.4,18,GREEN,True);add_text(s,'SegFormer maskesi',5.72,6.36,3,.4,18,GREEN,True)
    add_text(s,'2021 pilotu\nGerçek GPU çıkarımı\nYol ekseni: OSM',10.1,2.32,2.65,2.4,20)
    # 5 — screenshot.
    s=make_slide(prs,'Arayüz: analiz, yol kesimi ve iki plan aynı akışta',5,'Gerçek pilot ekranı')
    add_image(s,screenshot,.8,1.6,4.8,4.95,focus_y=.78)
    add_text(s,'Ekrandaki 719 × 660 piksellik AOI, CUDA ile analiz edildi.',6.07,2.1,6.2,1.2,23,TEXT,True)
    add_text(s,'6 OSM kesimi  •  14 görsel aday  •  3 müdahaleli iki plan',6.07,3.55,6.2,1.2,20,GREEN)
    add_text(s,'Bu kırsal pilot, Karabük kent merkezi için ölçüm değildir.',6.07,5.0,6.2,.9,18,MUTED)
    # 6 — formula.
    s=make_slide(prs,'Yağış hesabı yönlendirilebilir potansiyeli gösterir',6,'US EPA yeşil altyapı bağlamı')
    add_text(s,'20 mm × eşsiz sert yüzey alanı × 0,8',.9,2.22,11.6,.9,31,GREEN,True)
    add_text(s,'1 mm × 1 m² = 1 litre',.92,3.35,11,.75,25,TEXT)
    add_text(s,'25 m toplama yarıçapı ve 0,8 katsayı örnek varsayımdır. Eğim, giriş ve depolama doğrulanmadı.',.92,4.65,11.4,1.2,20,MUTED)
    # 7 — species.
    s=make_slide(prs,'Üç tür Türkiye’de doğal yayılışa sahip; pilot uyumu bilinmiyor',7,'Kew POWO ve OGM Karabük')
    for i,(a,b) in enumerate([('Adi gürgen','Carpinus betulus'),('Saçlı meşe','Quercus cerris'),('Gümüşi ıhlamur','Tilia tomentosa')]):
        y=2.04+i*1.27;add_rect(s,.92,y,11.4,1.0,(227,240,227),True)
        add_text(s,a,1.26,y+.19,4.1,.55,23,GREEN,True);add_text(s,b,6.13,y+.2,5.3,.55,21,TEXT)
    add_text(s,'Kök alanı, su ihtiyacı ve yeraltı hatları sahada incelenmeli.',.92,6.08,11.5,.6,17,MUTED)
    # 8 — plan comparison.
    s=make_slide(prs,'Aynı üç adayda iki farklı öncelik',8,'Gerçek AOI, varsayımsal taç ve yağış')
    for x,title,key in [(.9,'Azami gölge','maximum_shade'),(6.72,'Dengeli sürdürülebilirlik','balanced_sustainability')]:
        p=plans['plans'][key];add_rect(s,x,1.9,5.55,4.5,(226,239,226),True)
        add_text(s,title,x+.34,2.25,4.92,.55,23,GREEN,True)
        add_text(s,f"{p['selected_count']} aday",x+.35,3.14,4.9,.68,27,TEXT,True)
        add_text(s,f"{p['unique_road_corridor_crown_m2']:.1f} m² yol taç vekili",x+.35,4.12,4.9,.65,19)
        add_text(s,f"{p['potential_runoff_litres']:,.0f} L teorik akış",x+.35,5.15,4.9,.65,19)
    # 9 — evidence boundaries.
    s=make_slide(prs,'Ölçülen çıktı ile varsayım ayrı tutuluyor',9,'Kaynaklar ve sınırlar')
    for i,(heading,body) in enumerate([('Gerçek','2021 OAM ortofoto, SegFormer sınıf maskesi, OSM yol geometrisi'),
                                       ('Varsayım','5 m taç, 25 m su yarıçapı, yağış/katsayı ve prototip ağırlıklar'),
                                       ('Bilinmeyen','Yerel IoU, gölge/sıcaklık, tutulan su, tür uyumu, dikim izni')]):
        y=2.04+i*1.36;add_text(s,heading,.9,y,2.6,.6,25,GREEN,True)
        add_text(s,body,3.55,y,8.6,.92,20)
    # 10 — closing.
    s=make_slide(prs,'Sonraki adım: sahada doğrulamak',10,'SDG 11, 13, 15')
    add_text(s,'Parsel ve kurum izni',.92,2.2,5.6,.75,25,GREEN,True)
    add_text(s,'Toprak ve kök hacmi  •  drenaj ve eğim  •  erişilebilirlik',.92,3.08,10.8,1.0,21)
    add_text(s,'Uygulama sonrası benzer gün ve saatlerde gölge, hava sıcaklığı, tutulan su ve canlılık izlenebilir.',.92,4.48,11.4,1.4,22,TEXT)
    output=OUT/'GolgeKoridor_Pitch_CP5.pptx';prs.save(output)
    print('presentation',output,output.stat().st_size,'slides',len(prs.slides))


if __name__=='__main__':
    make_deck()
    make_video()
