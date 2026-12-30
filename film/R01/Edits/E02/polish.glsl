// @helpers
const float circle=6.28318530718;
float sq(float x){return x*x;}
float g(float x){return exp(-x*x);}
float nz(vec2 p){return grain(p)-.5;}
float weave(vec2 p){return nz(p)+.54*nz(2.53*p+3.74)+.247*nz(p*7.31-7.31);}
float filterAt(float x){return 1.-smoothstep(.4,1.18,abs(fwidth(x)));}
float windowLit(vec3 r,float blur){
    // Slender bright panes separated by a deep, colourless break.
    float x=r.x+.262*r.z;
    float panes=g((r.y+.21*x-.526)/(.072+blur))*(.61+.39*g((x+.49)/.247));
    panes+=.36*g((r.y-.119*x-.794)/(.026+blur));
    return panes;
}
vec3 atelier(vec3 r,float blur,float az){
    float ceiling=smoothstep(-.17,.46,r.y);
    vec3 env=mix(vec3(.103,.066,.041),vec3(.382,.402,.441),ceiling);
    env+=vec3(.256,.229,.178)*g((r.y+.182*r.x+.39)/.271);
    float pane=.24+1.33*g((r.x+.472-.137*az)/.56);
    env+=vec3(.93,.954,.995)*windowLit(r,blur)*pane;
    float area=smoothstep(-.27,.74,-r.z+.38*r.y);
    float bright=.196+.762*g((r.x+.249)/.647);
    float cloud=g((r.x+.194-.16*az)/.29)*g((r.y-.454)/.259);
    env+=area*bright*vec3(.235,.246,.299)+vec3(.59,.541,.473)*cloud*.71;
    float band=.42*exp(-abs(r.z+.34*r.x-.235)/.265);
    env*=1.-band*smoothstep(-.19,.39,r.y);
    float mullion=g((r.x+.29*r.z+.714-.267*az)/(.044+blur));
    return env*(1.-.49*mullion);
}
float castAt(float margin){
    vec3 a=L.xyz/L.w*.5+.5;
    if(max(abs(a.x-.5),abs(a.y-.5))>.494)return 1.;
    float cum=0.;
    for(int i=0;i<9;i++){
        float t=float(i)*2.399963;
        vec2 o=vec2(cos(t),sin(t))*sqrt(float(i))*.000433;
        float gap=(a.z-texture(depth,a.xy+o).r)*800.;
        cum+=smoothstep(margin,margin+.051,gap);
    }
    return 1.-cum*.11111111;
}
vec3 slope(vec3 geom,float d,vec3 mm,float factor){
    vec3 u=dFdx(mm),v=dFdy(mm);
    vec3 a=cross(v,geom),b=cross(geom,u);
    float j=dot(u,a);
    vec3 delta=(a*dFdx(d)+b*dFdy(d))*sign(j)/max(abs(j),.00000015);
    return normalize(geom-factor*delta/(1.+length(delta)*factor*.67));
}
vec3 stock(float sheet,vec2 xy){
    vec2 u=1.-abs(fract(xy*.5)*2.-1.);
    return texture(die,(vec2(sheet*3469.,0.)+20.5+586.*u)/4096.).gba;
}
float luma(vec3 p){return dot(p,vec3(.258,.63,.112));}
// @fabric
    float lam=.78,tau=.879,ib=.43,self=.039+.024*grain(uv),curl=.021,hair=.011;
// @base
    vec3 fill=vec3(.0),sun=vec3(.0);
    vec3 mm=P*20.;
    vec3 geom=n;
    float gate=1.;
    float tr=windowX+2.75;;
    float art=0.,heel=0.;
    vec2 dent=vec2(0.);
    if(mat==1||mat==5){
        gate=mat==5?0.:1.;
// @finish
        art=ink*gate;
        dent=(pigment.rg*255.-128.)*(gate/127.);
        heel=pigment.b*gate;
        if(loss==6){heel=0.;dent=vec2(0.);}
    }
    if(mat==2||mat==3||mat==6){
        vec2 desk=mm.xz;
        vec2 p=mat==2?uv:mat2(.9608,-.2773,.2773,.9608)*desk;
        float rad=length(desk);
        float edge=rad-12.57;
        float loose=smoothstep(.0,1.27,edge);
        float slant=mm.x+.328*mm.z;
        vec2 fold=vec2(weave(p*.172),weave(p*.193+vec2(7.2,11.2)));
        float wet=weave(.52*p+fold*.47);
        float face=1.;
        vec3 under=vec3(.704,.463,.257);
        float pupil=0.;
        float thick=0.;
        if(mat==2){
            vec2 t=p+vec2(.43,.36)*fold;
            vec2 torn=mat2(.793,.608,-.608,.793)*p;
            float felt=luma(stock(1.,t/vec2(19.3,18.2)+.375))-.831;
            float pulp=luma(stock(1.,(torn+.58*fold)/11.47+.214))-.831;
            float spall=weave(mat2(.924,-.383,.383,.924)*t*vec2(3.3,1.64)+.84*fold);
            float tuft=nz(torn*vec2(1.76,6.63)+.82*fold);
            float grit=nz((p.yx+p*vec2(1.67,-.91))*8.77+fold*2.87)*filterAt(p.y*11.73);
            float fleck=weave(torn*vec2(7.831,21.74)+.92*wet)*filterAt(torn.y*17.2);
            float curl=weave(vec2(.934*t.x+1.6*t.y,7.7*t.y-4.28*t.x)+vec2(fold.x,.14*spall));
            float raised=smoothstep(.24,.61,nz(torn*.773+fold*.14)+.096*wet);
            float tooth=felt+.39*pulp+.107*spall+.072*grit+.083*tuft+.083*fleck+(.032+.187*raised)*curl;
            float compressed=1.-smoothstep(-.21,.56,edge+.107*wet-.13*tooth);
            float h=tooth*mix(.036,.006,compressed)+.018*wet+.016*fold.y;
            h-=compressed*.018*smoothstep(-.24,.107,tooth);
            n=slope(n,h,mm,.88);
            thick=.127*fold.x+.053*fold.y+.137*wet+.687*tooth;
            face=.845+.32*dot(light,n)-.054*compressed;
            face+=.041*smoothstep(.07,.157,tooth)*(1.-compressed);
            under=mix(vec3(.628,.369,.182),vec3(.811,.582,.366),clamp(.47+.38*wet+.36*fold.x,0.,1.));
            under*=max(.35,.933+thick);
            under+=vec3(.08,.06,.041)*smoothstep(.04,.59,1.-geom.y);
            under*=.734+.266*geom.y;
            pupil=.024*pow(max(.0,dot(normalize(v+light),n)),28.);
        }else if(mat==6){
            float val=smoothstep(.16,.97,uv.x);
            under=mix(vec3(.351,.173,.071),vec3(1.13,.844,.567),val);
            under*=.936+.152*wet;
            face=.749+.51*dot(n,light);
        }else{
            // Crosscut of the waxed bench, viewed beyond the lifted edge.
            vec2 cut=mat2(.871,-.492,.492,.871)*desk;
            cut.y+=.47*sin(.371*cut.x+.31*cut.y)+.189*fold.x;
            float streak=nz(cut*vec2(.257,15.2));
            float ray=weave(cut*vec2(.187,1.44));
            cut.y+=.068*ray+.032*wet;
            float pore=nz(cut*vec2(3.13,32.87));
            float grainB=luma(stock(0.,cut/vec2(13.81,10.84)+.71))-.309;
            vec3 col=stock(0.,cut/vec2(29.7,16.2)+vec2(.13,.39));
            float form=sin(cut.y*6.214+1.73*ray+.36*wet);
            float running=1.12+.49*ray+.48*streak+.16*form+.33*pore+.18*wet;
            under=mix(pow(max(vec3(.0),col),vec3(2.12)),vec3(.224,.093,.042),.296)*max(.21,running+1.28*grainB);
            n=slope(n,.020*(grainB+.31*ray+.22*pore+.23*streak+.28*form),mm,.92);
            pupil=.078*pow(max(.0,dot(normalize(v+light),n)),23.);
            face=.704+.61*dot(n,light);
            float a=p.y;
            float deckle=-19.86+.236*sin(a*.411)+.091*cos(.781*a-2.75)+.119*sin(1.35*a-.56)*sin(.229*a-.46)+.048*cos(a*4.06-.75);
            deckle+=.265*g((a+.11)/.54)+.128*g((a+2.19)/.17)+.012*pore;
            float slot=1.-.574*exp(-max(.0,deckle-p.x)*6.6);
            under*=slot*(.81+.19*castAt(.063));
            pupil*=slot;
        }
        float band=(1.-.583*smoothstep(9.,26.,slant-.856*tr))*(.81+.097*sin(.124*p.x-.11*p.y)+.073*fold.y);
        band*=mix(.715,1.105,smoothstep(-19.8,-1.1,mm.x+mm.z+.81*fold.y));
        // Area cast from the turned shoulder, broadening with flight to the page.
        vec2 reach=-light.xz/light.y;
        float dist=length(desk-reach*1.474)-12.55;
        float heel0=length(desk-reach*.649)-12.695;
        float foot=length(desk-reach*1.823)-12.18;
        float pen=min(min(dist/.424,heel0/.213),foot/.521)+.088*wet;
        float beam=smoothstep(-1.13,1.06,pen);
        float lip=exp(-max(.0,rad-12.43)*2.82);
        float contact=(1.-.828*lip)*(.67+.33*smoothstep(-.1,1.33,edge));
        fill=(under*vec3(.779,.887,1.09)*(.289+.129*beam)+pupil*.17)*band*contact;
        sun=(under*vec3(1.287,1.17,1.03)*face+pupil)*band*beam*contact;
    }else{
        vec2 st=(mat==1||mat==5)?uv.yx:mat==4?uv:uv.yx;
        float a=mat==0?uv.y/12.7:atan(st.y,st.x);
        float rad=(mat==1||mat==5)?length(st):12.7;
        vec2 broad=mat==0?st*vec2(.66,2.36):st*vec2(.71,1.14);
        float haze=weave(broad*.39)+.54*nz(broad*2.67)+.162*nz(broad*9.2);
        float micro=weave(st*vec2(29.03,11.09))+.46*nz(st*86.1);
        float wheel=(mat==1||mat==5)?rad+.015*haze:uv.x+.011*haze;
        float drag=nz(vec2(st.x*2.8,wheel*67.5))+.64*nz(vec2(st.x*.77,wheel*138.14));
        float stroke=nz(vec2(.68*st.x,.31*st.x+104.*st.y+2.32*nz(broad)));
        float pits=smoothstep(.38,.49,nz(st*18.32))*(.213+.787*smoothstep(.104,.58,haze));
        float height=.00043*micro+.00053*stroke+.00062*drag+.0048*haze-.0026*pits;
        float tooth=1.-smoothstep(.041,.16,length(fwidth(st)));
        n=slope(n,height,mm,.59);
        if(mat==1||mat==5){
            vec2 u=dFdx(uv.yx),b=dFdy(uv.yx);
            vec3 rx=dFdx(mm),ry=dFdy(mm);
            float det=u.x*b.y-u.y*b.x;
            vec3 e=normalize((b.y*rx-u.y*ry)*sign(det)+vec3(1.e-10));
            vec3 s=cross(e,geom);
            n=normalize(n-.884*(dent.x*e+dent.y*s));
        }
        vec3 r=reflect(-v,n);
        float pearl=mat==4?.085:.18;
        float clouding=.123*haze+.049*micro+.088*drag+.041*stroke;
        float patina=smoothstep(-.02,.69,haze+.141*drag+.268*micro);
        vec3 silver=mix(vec3(1.024,1.031,1.086),vec3(.852,.685,.511),patina*.635);
        vec3 env=atelier(r,max(.054,.78*pearl+clouding*.42),tr);
        if(mat==1||mat==5){
            float oval=length((mm.xz+vec2(3.7,2.14))*vec2(.108,.085));
            float plunge=mm.x+.35*mm.z+.53*tr;
            float skim=1.-.32*smoothstep(1.,14.,plunge);
            float keyline=mm.x-.54*mm.z+9.*r.x+tr*4.+.213*haze;
            float sky=1.-.774*smoothstep(-4.7,8.35,keyline);
            float bar=g((keyline+3.66)/1.43)+.41*g((keyline-8.1)/.854);
            env=env*(.28+.517*sky)*skim+vec3(.047,.041,.036)*g(oval);
            env+=vec3(.306,.314,.332)*bar;
            env*=.70+.30*smoothstep(-.79,-.19,r.x);
            env+=vec3(.117,.079,.041)*g((keyline-6.71)/1.72);
            env+=vec3(.107,.119,.16)*g((r.y-.17)/.239);
            env*=.834+.194*smoothstep(-11.,4.,mm.z-2.3*tr);
            env*=1.-.093*g((rad-11.462)/.41);
        }else if(mat==0){
            float spot=dot(normalize(vec3(-.81,.38,.68)),n);
            float crest=g((n.y-.596)/.238);
            float lantern=.19+.42*g((n.x+.85)/.184)+.72*g((n.x+.45)/.114);
            float upsweep=g((r.y-.186+.084*r.x)/.208);
            env*=.67+.21*smoothstep(-.116,.93,n.y);
            env+=vec3(1.27,1.097,.844)*(crest*lantern+.81*upsweep*max(0.,-r.x));
            env+=vec3(.073,.086,.116)*smoothstep(-.67,.5,r.x);
            env+=vec3(.079,.092,.152)*g((r.y+.44)/.145);
            env*=.69+.33*cos(3.3*r.y+.341);
            vec3 rim=normalize(vec3(mm.x,0.,mm.z));
            float west=dot(rim,normalize(vec3(-.636,.0,.771)));
            float diff=length(vec2(uv.x+.351,(uv.y-12.7*5.86781469282)*1.4));
            float tool=nz(vec2(.67*uv.y+5.1*uv.x,uv.x*84.+.18*haze));
            float lent=g((r.x+.741)/.39)*g((r.y+.183*r.x+.48)/.084);
            float zone=smoothstep(-.12,.71,n.y);
            float blockedPane=g((n.y-.236-.21*n.x-.056*nz(st*4.2))/.157);
            float hot=g((n.y-.659)/.131)*g((rim.x+.616+.016*tr)/.093);
            env*=.732+(.19*weave(st*3.1)+.176*tool+.21*micro)*tooth;
            env*=1.-.526*blockedPane;
            env*=1.-.395*g((uv.x+.615+.016*haze)/.052);
            env*=1.-.62*g((uv.x-.482+.018*drag)/.087);
            env+=vec3(1.4,1.143,.883)*hot*(.86+.32*drag);
            env+=vec3(.682,.713,.777)*lent;
            env+=vec3(.168,.163,.164)*g((uv.x+.775+.016*haze)/.035);
            env+=vec3(.337,.225,.14)*g((diff-.197)/.049);
            env+=vec3(.422,.416,.396)*g((r.y-.132*r.x-.499)/.077);
            env*=1.-.395*g((uv.x+.912)/.212);
            float nick=uv.y-12.7*5.86781469282+.16*(uv.x+.395);
            env*=1.-.754*g(nick/.123)*g((uv.x+.349)/.41);
            env+=vec3(.68,.548,.404)*g((nick+.146)/.037)*g((uv.x+.371)/.179);
        }
        float occlusion=1.;
        if(mat==1||mat==5){
            occlusion=.72+.28*castAt(.049);
            float ribbon=g((st.y-(-7.12+.056*sq(st.x-1.45)+.00048*sq(st.x-1.45)*(st.x-1.45))+.036)/.062);
            occlusion*=1.-.58*ribbon*gate*(.16+.84*g((st.x-2.451)/.376));
        }
        if(mat==4){
            float under=smoothstep(-.48,.369,n.y);
            env=mix(vec3(.048,.031,.018),env,.044+.954*under);
            env+=vec3(2.384,1.797,.982)*g((r.x+.4)/.205)*g((r.y-.516)/.19);
            float chisel=.42*weave(uv*vec2(108.,2.01))+.37*weave(uv*vec2(42.,9.5))+.12*nz(uv*vec2(402.,19.));
            float scrape=nz(vec2(uv.x*186.+.44*sin(3.12*uv.y),uv.y*.69));
            env*=max(.26,.78+.36*chisel+.124*scrape);
            env*=1.-.254*g((uv.y-1.443+.064*scrape)/.091);
            // The slipped return of the graver crosses the raised lip. In
            // physical mm a 22 micron nick has two lit edges and one foot.
            float a=uv.y;
            float lap=smoothstep(.079,2.887,a);
            float axis=2.461+.056*lap*lap*(1.728-.728*lap)+.00077*sin(a*6.31);
            float score=(uv.x-axis)/(.0092+.00126*sin(a*2.21));
            float line=g(score*.93);
            float wick=g((score+.67)/.29)+.58*g((score-1.14)/.31);
            float life=smoothstep(-.11,.04,a)*(1.-smoothstep(2.91,3.57,a));
            env*=1.-.864*line*life;
            env+=life*vec3(.235,.188,.126)*wick*(.77+.23*chisel);
            env+=vec3(.043,.027,.014)*g((uv.y-.999+.014*chisel)/.313)*(1.+.89*scrape);
        }
        float steel=1.-.981*art;
        vec3 stain=vec3(.042,.033,.028)*art*(1.-.826*heel);
        float fine=.877+clouding+.175*haze-.19*pits*tooth;
        fill=(env*silver*max(.26,fine)*steel+stain)*occlusion;
        float sparkle=pow(max(.0,dot(n,normalize(light+v))),131.);
        sun=vec3(1.216,1.043,.85)*sparkle*(1.497+clouding)*steel;
        if(mat==1||mat==5){
            float bevel=smoothstep(.34,.91,length(dent))*g((dot(n,light)-.854)/.175);
            sun+=vec3(.672,.576,.416)*bevel*(.21+.79*tooth);
        }
        if(mat==4)sun*=.023+smoothstep(-.094,.51,n.y);
    }
