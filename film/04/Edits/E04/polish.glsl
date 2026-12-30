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
    if(mat==2||mat==3){
        float dark=mat==3?1.:0.;
        float lint=weave(uv*vec2(4.86,23.29))+.62*weave(uv*vec2(36.55,16.3));
        float laid=.18*cos(uv.y*10.93+1.29*nz(uv*.79))*filterAt(uv.y*1.67);
        float nodule=nz(uv*.31)+.55*nz(.945*uv)+.22*lint;
        float warm=.89+.113*sin(uv.x*.124-.11*uv.y)+.054*nodule;
        vec3 under=mix(vec3(.746,.462,.27),vec3(.089,.031,.012),dark);
        float slant=mm.x+.328*mm.z;
        float blank=1.-smoothstep(-19.8,-10.1,mm.x+.16*mm.z);
        float inked=weave(uv*vec2(11.,1.77));
        float wire=.5+.5*sin((uv.y-.069*uv.x+.042*inked)*16.);
        under*=1.-.084*(wire-.5)*filterAt(uv.y*2.72)+.115*inked;
        under*=mix(.697+.153*nz(uv*.111),1.08,smoothstep(-16.3,1.,mm.x+mm.z+.32*inked));
        float band=1.-.593*smoothstep(8.,25.,slant-.856*tr);
        float distance=length(mm.xz)-12.699;
        float contact=1.-.71*exp(-max(.0,distance)*1.727);
        float beam=castAt(.031);
        float lamp=band*(.725+.061*lint+.094*nodule+.038*laid)*warm;
        fill=under*lamp*vec3(.735,.865,1.12)*(.303+.142*beam)*contact;
        sun=under*lamp*beam*vec3(1.378,1.212,1.13)*contact;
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

