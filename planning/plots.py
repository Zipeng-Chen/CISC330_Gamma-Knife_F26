import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle
import numpy as np

from .analysis import OUT
from .field import (ISOCENTER, PTV_RADIUS, OAR_CENTER, OAR_RADIUS, SHELL_RADIUS,
                    RX, SHELL_LIMIT, OAR_LIMIT, in_head)

TEAL, ORANGE, BLUE = "#087a77", "#bd4816", "#324d79"


def draw(axes, dose, shell, shell_dose, volumes, minutes, count):
    fig, panels = plt.subplots(1,3, figsize=(13,4.95))
    fig.subplots_adjust(left=.06,right=.915,top=.79,bottom=.23,wspace=.24)
    fig.text(.06,.92,"Dose through the target and organ at risk",fontsize=17, weight="bold")
    fig.text(.06,.855,f"One shot   /   {count} active beams   /   {minutes:.1f} min   /   MRI RAS in mm",fontsize=11)
    cmap = plt.get_cmap("magma").copy()
    cmap.set_bad("#e5eaf0")
    upper = np.ceil(np.nanmax(dose)/10)*10
    for ax, (dim, value) in zip(panels, [(2, ISOCENTER[2]), (1,ISOCENTER[1]), (2,OAR_CENTER[2])]):
        i,j = [k for k in range(3) if k!=dim]
        x,y = axes[i], axes[j]
        sl = np.take(dose, np.argmin(abs(axes[dim]-value)), axis=dim).T
        im = ax.pcolormesh(x,y,sl,cmap=cmap, vmin=0,vmax=upper, shading="nearest")
        for center, radius, color, style in ((ISOCENTER,PTV_RADIUS,"#65edeb","-"),
                                               (OAR_CENTER,OAR_RADIUS,"#a8f672","-"),
                                               (ISOCENTER,SHELL_RADIUS,"#e0ddff",":")):
            sq = radius**2-(value-center[dim])**2
            if sq>0:
                ax.add_patch(Circle((center[i],center[j]),np.sqrt(sq),fill=False,
                                    color=color,ls=style,lw=1.6))
        if np.nanmax(sl)>RX:
            ax.contour(x,y,sl,levels=[RX],colors="white",linewidths=1.35,linestyles="--")
        ax.set(aspect="equal",xlabel="XYZ"[i]+" (mm)",ylabel="XYZ"[j]+" (mm)",
               title=f"{'Axial' if dim==2 else 'Coronal'}    {'XYZ'[dim]} = {value:g} mm")
        ax.tick_params(labelsize=8)
    fig.colorbar(im,cax=fig.add_axes([.935,.242,.013,.535]),label="Gy")
    labels = ["PTV", "OAR", "20 mm beyond PTV", "40 Gy contour"]
    lines = [Line2D([],[],color=c,ls=ls,lw=2) for c,ls in zip(
        ("#65edeb","#a8f672","#e0ddff","white"),("-","-",":","--"))]
    fig.legend(lines,labels,ncol=4,loc="lower center",bbox_to_anchor=(.5,.013),
               facecolor="#1d2333",labelcolor="white",framealpha=1)
    fig.savefig(OUT/"slices.png",dpi=160)
    plt.close(fig)

    fig,(ax,bx) = plt.subplots(1,2,figsize=(11,4.4),layout="constrained")
    for v, label, color in zip(volumes,("PTV","OAR"),(TEAL,ORANGE)):
        x = np.r_[0., np.sort(v), upper]
        y = np.r_[100., 100*(1-np.arange(len(v))/len(v)), 0.]
        ax.step(x,y,where="pre",color=color,lw=2,label=label)
    for x, color in [(RX,TEAL),(OAR_LIMIT,ORANGE)]:
        ax.axvline(x,ls="--",lw=1,color=color)
        ax.text(x+1,49,f"{x:g} Gy",color=color,rotation=90)
    ax.set(title="Cumulative dose by volume", xlabel="Dose (Gy)", ylabel="Volume receiving at least this dose (%)",
           xlim=(0,upper),ylim=(-2,105))
    ax.legend(loc="lower center")
    mask = in_head(shell)
    u = (shell[mask]-ISOCENTER)/SHELL_RADIUS
    lon = np.degrees(np.arctan2(u[:,1],u[:,0]))
    lat = np.degrees(np.arcsin(u[:,2]))
    sc = bx.scatter(lon,lat,c=shell_dose[mask],s=4,linewidths=0,cmap="viridis",vmin=0,vmax=SHELL_LIMIT)
    bx.set(title=f"Dose on the {SHELL_RADIUS:g} mm shell",xlabel="Longitude about PTV (degrees)",
           ylabel="Latitude (degrees)",xlim=(-180,180),ylim=(-90,90),facecolor="#e5eaf0")
    bx.set_xticks([-180,-90,0,90,180])
    bx.set_yticks([-90,-45,0,45,90])
    fig.colorbar(sc,ax=bx,label="Gy")
    fig.savefig(OUT/"coverage.png",dpi=160)
    plt.close(fig)