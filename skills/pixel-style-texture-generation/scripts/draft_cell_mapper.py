"""Draft-to-native cell voting. Pillow required. No resize/blur/quantize is used.
One source region -> one hard-alpha target pixel; decision reports are review evidence,
not a claim of inferred lighting or a complete artistic acceptance test.
"""
from __future__ import annotations
import argparse, colorsys, hashlib, json, math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageChops

FAMILIES = ('red','orange','yellow','yellow-green','green','cyan','blue','purple','magenta','black','gray','white')

@lru_cache(maxsize=131072)
def hue_family(rgb):
    """Broad colour families; wrap-around reds join. Low chroma is not forced into red."""
    h,s,v = colorsys.rgb_to_hsv(*(c/255 for c in rgb))
    if s < .12:
        return 'black' if v < .20 else ('white' if v >= .80 else 'gray')
    h *= 360
    if h < 15 or h >= 345:return 'red'
    for edge,name in [(45,'orange'),(75,'yellow'),(105,'yellow-green'),(165,'green'),(195,'cyan'),(255,'blue'),(285,'purple'),(345,'magenta')]:
        if h < edge:return name
    raise AssertionError('unreachable')

@lru_cache(maxsize=131072)
def oklab(rgb):
    lin = [c/255/12.92 if c/255 <= .04045 else ((c/255+.055)/1.055)**2.4 for c in rgb]
    r,g,b = lin
    l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3)
    m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3)
    s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    return (.2104542553*l+.7936177850*m-.0040720468*s,1.9779984951*l-2.4285922050*m+.4505937099*s,.0259040371*l+.7827717662*m-.8086757660*s)

def axis_regions(length,count):
    """Exact fractional area of source unit pixels, including non-divisible lengths."""
    if length<=0 or count<=0:raise ValueError('Positive dimensions required')
    regions=[]
    for i in range(count):
        a=i*length/count;b=(i+1)*length/count
        regions.append([(p,max(0.,min(p+1,b)-max(p,a))) for p in range(math.floor(a),min(length,math.ceil(b)))])
    return regions

def pad_to_aspect(im,size):
    w,h=size;g=math.gcd(w,h);bw,bh=w//g,h//g;k=max(math.ceil(im.width/bw),math.ceil(im.height/bh))
    canvas=Image.new('RGBA',(k*bw,k*bh));offset=((canvas.width-im.width)//2,(canvas.height-im.height)//2)
    canvas.paste(im,offset)  # No mask here: copy alpha once, do not square it.
    return canvas,offset

def representative(colors,shade='auto'):
    """Select an observed RGB in the winning family; never output an averaged RGB.
    Auto selects a modal Oklab-lightness band. Shading roles are human hints,
    selecting weighted lightness quantiles, not an alleged automatic light detector.
    """
    if shade not in ('auto','dark','mid','light'):raise ValueError('shade must be auto/dark/mid/light')
    tones=defaultdict(dict)
    for rgb,weight in colors.items():tones[min(7,int(oklab(rgb)[0]*8))][rgb]=weight
    masses={t:sum(cs.values()) for t,cs in tones.items()}
    if shade=='auto':tone=min(masses,key=lambda t:(-masses[t],t))
    else:
        q={'dark':.15,'mid':.5,'light':.85}[shade]*sum(masses.values());c=0
        for tone in sorted(masses):
            c+=masses[tone]
            if c>=q:break
    choices=tones[tone];total=sum(choices.values())
    center=[sum(oklab(rgb)[i]*a for rgb,a in choices.items())/total for i in range(3)]
    chosen=min(choices,key=lambda rgb:(sum((oklab(rgb)[i]-center[i])**2 for i in range(3)),-choices[rgb],rgb))
    return chosen, {'shade':shade,'tone_band':tone,'tone_band_shares':{str(t):round(m/sum(masses.values()),7) for t,m in sorted(masses.items())},'representative':'observed RGB nearest weighted Oklab centroid within selected lightness band'}

def centering_audit(image):
    """Whole visible-alpha bounds. An integer grid permits at most 0.5px error.
    This is a geometric diagnostic only: no pixel is moved, recoloured or cropped.
    """
    bbox = image.convert('RGBA').getchannel('A').getbbox()
    result = {'policy': 'complete visible-alpha bounds; opposing margins differ by at most one native pixel',
              'canvas_center': [(image.width-1)/2, (image.height-1)/2],
              'bbox': list(bbox) if bbox else None, 'centered': False,
              'empty': bbox is None, 'applied_translation': [0, 0],
              'limitations': ['does not identify semantic foreground or stray noise',
                              'does not infer visual centre of mass',
                              'does not automatically centre the draft or output']}
    if bbox is None:
        return result
    left, top, right, bottom = bbox
    margins = {'left': left, 'right': image.width-right,
               'top': top, 'bottom': image.height-bottom}
    differences = [margins['left']-margins['right'], margins['top']-margins['bottom']]
    result.update({'margins': margins, 'center_offset': [v/2 for v in differences],
                   'centered': all(abs(v) <= 1 for v in differences)})
    return result

def map_cells(image,size=(16,16),hints=None):
    """RGBA input must already have explicit foreground/background semantics.
    Visible weights=area*alpha; transparency=area*(1-alpha). Max category wins;
    a tie prefers blank, otherwise deterministic family order and a review flag.
    """
    if image.mode!='RGBA':raise ValueError('map_cells requires explicit RGBA input')
    w,h=size
    if not (isinstance(w,int) and isinstance(h,int) and w>0 and h>0):raise ValueError('Target size must be positive integers')
    hints={} if hints is None else hints
    if not isinstance(hints,dict):raise ValueError('Hints must be a JSON object')
    for key,hint in hints.items():
        if not str(key).isdigit() or not 1<=int(key)<=w*h or str(int(key))!=str(key):raise ValueError('Hint cell numbers must be canonical 1-based row-major integers')
        if not isinstance(hint,dict) or set(hint)-{'shade','reason'}:raise ValueError('Hints accept shade/reason only; hue/alpha overrides must be reviewed separately')
        if not isinstance(hint.get('reason'),str) or not hint['reason'].strip():raise ValueError('A shading hint needs a nonempty string reason')
        if hint.get('shade','auto') not in ('auto','dark','mid','light'):raise ValueError('Invalid shade hint')
    out=Image.new('RGBA',(w,h));pixels=image.load();xs=axis_regions(image.width,w);ys=axis_regions(image.height,h);area=image.width*image.height/(w*h);cells=[]
    for y,yr in enumerate(ys):
        for x,xr in enumerate(xs):
            number=y*w+x+1;vote=defaultdict(float);rgb_counts=defaultdict(lambda:defaultdict(float))
            for sy,wy in yr:
                for sx,wx in xr:
                    r,g,b,a=pixels[sx,sy];weight=wx*wy;visible=weight*a/255
                    vote['transparent']+=weight-visible
                    if a:
                        rgb=(r,g,b);family=hue_family(rgb);vote[family]+=visible;rgb_counts[family][rgb]+=visible
            ranking=sorted(vote.items(),key=lambda kv:(-kv[1],0 if kv[0]=='transparent' else 1,kv[0]))
            maximum=ranking[0][1];tied=[name for name,weight in ranking if abs(weight-maximum)<=area*1e-10]
            winner='transparent' if 'transparent' in tied else sorted(tied)[0]
            share=vote[winner]/area;second=max((a for k,a in vote.items() if k!=winner),default=0)/area
            assert math.isclose(sum(vote.values()),area,rel_tol=1e-8,abs_tol=1e-8)
            hint=hints.get(str(number),{});detail={};rgb=None
            if winner!='transparent':
                rgb,detail=representative(rgb_counts[winner],hint.get('shade','auto'));out.putpixel((x,y),(*rgb,255))
            cell={'number':number,'x':x,'y':y,'source_bounds':[x*image.width/w,y*image.height/h,(x+1)*image.width/w,(y+1)*image.height/h],'winner':winner,'winner_share':round(share,7),'margin':round(share-second,7),'category_shares':{k:round(a/area,7) for k,a in ranking if a>0},'rgba':list(out.getpixel((x,y))),'review':len(tied)>1 or share<.5 or share-second<.1,'ties':tied if len(tied)>1 else [],'color_selection':detail}
            if hint:cell['human_shading_hint']=hint
            cells.append(cell)
    return out, {'algorithm':'area-alpha hue-family vote v1','size':list(size),'source_size':list(image.size),'numbering':'1-based, row-major; x=(n-1)%width, y=(n-1)//width','transparent_policy':'transparent is an independent competing category; ties prefer transparent','color_policy':'winning hue only, observed representative in modal tone band; optional documented human shading hints','not_performed':['automatic shadow detection','automatic background removal','same-color-cluster breakup','artistic acceptance','in-game validation'],'review_cell_count':sum(c['review'] for c in cells),'centering':centering_audit(out),'cells':cells}

def convert(source,size,mask=None,opaque=False,crop=None,hints=None):
    if mask is not None and opaque:raise ValueError('Use a mask or explicit opaque mode, not both')
    with Image.open(source) as opened:
        im=opened.convert('RGBA');source_mode=opened.mode
    source_size=im.size
    if mask is not None:
        with Image.open(mask) as m:
            if m.size!=im.size:raise ValueError('Mask size must match original draft')
            if m.mode not in ('1','L'):raise ValueError('Explicit mask must be 1/L; RGB conversion can misread its semantics')
            im.putalpha(ImageChops.multiply(im.getchannel('A'),m.convert('L')))
    if opaque:im.putalpha(255)
    if not opaque and mask is None and im.getchannel('A').getextrema()==(255,255):raise ValueError('Opaque draft: provide a verified mask, transparent draft, or --opaque; background colour is not inferred')
    if crop is not None:
        if len(crop)!=4 or not all(isinstance(v,int) for v in crop):raise ValueError('Crop needs four integer coordinates')
        l,t,r,b=crop
        if not(0<=l<r<=im.width and 0<=t<b<=im.height):raise ValueError('Crop outside source')
        im=im.crop(crop)
    im,offset=pad_to_aspect(im,size);out,report=map_cells(im,size,hints)
    report.update({'source_mode':source_mode,'original_source_size':list(source_size),'crop':list(crop) if crop else None,'padding_offset':list(offset),'effective_source_size':list(im.size),'color_assumption':'RGB byte values treated as sRGB; no automatic ICC conversion','mask_sha256':hashlib.sha256(Path(mask).read_bytes()).hexdigest() if mask else None,'background_semantics':'explicit opaque' if opaque else ('source alpha intersected with verified caller mask' if mask else 'source alpha'),'source_sha256':hashlib.sha256(Path(source).read_bytes()).hexdigest()})
    return out,report

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('source',type=Path);parser.add_argument('--size',default='16x16');parser.add_argument('--mask',type=Path);parser.add_argument('--opaque',action='store_true');parser.add_argument('--crop',help='left,top,right,bottom on original draft');parser.add_argument('--hints',type=Path);parser.add_argument('--out',required=True,type=Path);parser.add_argument('--report',required=True,type=Path);parser.add_argument('--overwrite',action='store_true');parser.add_argument('--require-centered',action='store_true',help='Reject off-centre or empty output before writing; never translate voted pixels')
    args=parser.parse_args()
    try:
        size=tuple(int(v) for v in args.size.lower().split('x'))
        if len(size)!=2 or any(v<=0 for v in size):raise ValueError('Use --size WxH with positive dimensions')
        crop=tuple(int(v) for v in args.crop.split(',')) if args.crop else None
        hints=json.loads(args.hints.read_text(encoding='utf-8-sig')) if args.hints else None
        inputs=[p.resolve() for p in (args.source,args.mask,args.hints) if p is not None];outputs=[args.out.resolve(),args.report.resolve()]
        if len(set(outputs))!=2 or any(p in inputs for p in outputs):raise ValueError('Output/report must be distinct and cannot overwrite any input')
        if not args.overwrite and any(p.exists() for p in outputs):raise ValueError('Output exists; choose a new path or explicitly --overwrite')
        out,report=convert(args.source,size,args.mask,args.opaque,crop,hints)
        report['hints_sha256']=hashlib.sha256(args.hints.read_bytes()).hexdigest() if args.hints else None
        if args.require_centered and not report['centering']['centered']:
            raise ValueError('Visible subject is not centered or is empty; fix draft layout and remap. No output/report written.')
        for p in outputs:p.parent.mkdir(parents=True,exist_ok=True)
        out.save(args.out,format='PNG');args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        print(json.dumps({'output':str(args.out.resolve()),'size':size,'review_cells':report['review_cell_count'],'centered':report['centering']['centered'],'status':'cell-vote candidate; shading/shape/cluster review still required'},ensure_ascii=False))
    except (ValueError,OSError) as e:parser.error(str(e))

if __name__=='__main__':main()
