"""Rebuild both figures from the published CSV and timing records."""
from pathlib import Path
import csv
import json
import numpy as np
from matplotlib import pyplot as plt
from sound import WINDOWS, counts

def distribution(peaks,tolerance=.05):
    prob=np.ones(1)
    for w,p in zip(WINDOWS,peaks):
        length=(w['stop']-w['start'])/24
        t=(np.array(w['plants'])-w['start'])/24
        pt=np.asarray(p)-w['start']/24
        # The published audio times are rounded to 0.1 ms. STFT times lie on a 5 ms grid.
        z=counts(t,np.rint(pt*200)/200,length,tolerance)
        prob=np.convolve(prob,np.bincount(z)/len(z))
    return prob

PAPER,INK,MUTED,GREEN,ORANGE='#f6f5f0','#1b2421','#5f6b66','#1c7262','#d37335'

def style(axis):
    axis.set_facecolor(PAPER)
    axis.spines[['top','right','left']].set_visible(False)
    axis.grid(axis='y',color='#d9dfdb')
    axis.set_axisbelow(True)
    axis.tick_params(length=0,pad=7)

def heading(axis,title,note):
    axis.set_title(title,loc='left',size=17,fontweight='bold',pad=30)
    axis.text(0,1.05,note,transform=axis.transAxes)

def sound_figure(out):
    a=json.loads((out/'audio.json').read_text())
    pmf=distribution(a['peaks_s'])
    obs=a['tests'][0]['hits']
    print('Upper tail',pmf[obs:].sum(),'Mean',np.arange(len(pmf))@pmf)
    fig,ax=plt.subplots(figsize=(7.5,4.4),facecolor=PAPER)
    fig.subplots_adjust(left=.11,right=.96,top=.75,bottom=.18)
    style(ax)
    ax.bar(np.arange(len(pmf)),pmf*100,color=[ORANGE if i>=obs else GREEN for i in range(len(pmf))])
    ax.set(xlim=(16,47),xlabel='Contacts near an onset (out of 66)',ylabel='Shifted trials (%)')
    ax.annotate('35 observed',(35,pmf[35]*100),(37,10),arrowprops={'arrowstyle':'->'})
    heading(ax,'Clanks and foot plants','All 1 ms circular shifts, combined across four windows')
    fig.savefig(out/'diagnostics.png',dpi=150)

def waist_figure(out):
    def rows(name):
        with (out/name).open(newline='') as f:
            return list(csv.DictReader(f))
    widths,joint=rows('widths.csv'),rows('joint.csv')
    fig,ax=plt.subplots(1,3,figsize=(13,5),sharey=True,facecolor=PAPER)
    fig.subplots_adjust(left=.06,right=.98,top=.77,bottom=.15,wspace=.12)
    for axis,view,key in zip(ax,('outdoor','indoor'),(162,3411)):
        style(axis)
        mine=[r for r in widths if r['view']==view]
        for r in mine:
            x=int(r['frame'])-key
            color=ORANGE if x==0 else GREEN
            if r['lowest']:
                ends=float(r['lowest'])*100,float(r['highest'])*100
                axis.vlines(x,*ends,color=color,lw=2,alpha=.55)
                axis.plot([x,x],ends,'_',ms=7,mew=2,color=color,alpha=.55)
            if r['width']:
                axis.plot(x,float(r['width'])*100,'o',ms=9,color=color)
            else:
                axis.plot(x,3,'x',ms=7,mew=2,color=MUTED)
        found=sum(bool(r['width']) for r in mine)
        heading(axis,f'{view.capitalize()}, covered',f'Stated setting works in {found} of 11 frames')
        axis.set_xlabel(f'Frame offset from frame {key}')
    style(ax[2])
    for column,label,face,shift in (('of_torso','Share of torso width',GREEN,-.12),('of_hips','Share of hip width',PAPER,.12)):
        by_frame={}
        for r in joint:
            if r[column]:
                by_frame.setdefault(int(r['frame'])-428,[]).append(float(r[column])*100)
        for x,v in by_frame.items():
            ax[2].vlines(x+shift,min(v),max(v),color=GREEN,lw=2,alpha=.55)
            ax[2].plot(x+shift,np.median(v),'o',ms=9,mfc=face,mec=GREEN,mew=2,label=label if x==0 else None)
    for x in set(range(-5,6))-set(by_frame):
        ax[2].plot(x,3,'x',ms=7,mew=2,color=MUTED)
    ax[2].legend(frameon=False,loc='upper left')
    heading(ax[2],'Hallway, bare joint','Visible gap to visible gap, three rows per frame')
    ax[2].set_xlabel('Frame offset from frame 428')
    ax[0].set(ylim=(0,62),ylabel='Dark strip / body width (%)')
    for axis in ax:
        axis.set_xlim(-5.7,5.7)
    ax[1].text(0,7,'× = stated setting fails',ha='center',color=MUTED)
    ax[2].text(-5.3,7,'× = gap not visible',color=MUTED)
    fig.text(.06,.02,'Dots: stated setting (bare joint: middle value). Lines: range across settings or rows. Orange: frame shown in the comparison image.',color=MUTED,size=9.5)
    fig.savefig(out/'waist-widths.png',dpi=130)

if __name__=='__main__':
    sound_figure(Path('results'))
    waist_figure(Path('results'))
