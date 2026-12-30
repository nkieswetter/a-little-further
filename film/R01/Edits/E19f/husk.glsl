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
float tint(float x){return x-floor(x);}
float twine(float x){return cos(circle*x)*(1.-smoothstep(.27,.77,fwidth(x)));}
float saw(float x){return abs(fract(x+.5)-.5);}
vec3 dayref(vec3 r){
    float rim=g((r.y-.081)/.078);
    vec3 tint=mix(vec3(.133,.103,.032),vec3(.291,.493,.79),smoothstep(.0,.34,r.y));
    return tint+rim*vec3(.642,.662,.686)+vec3(1.82,1.551,1.07)*pow(sat(dot(r,light)),62.);
}
void airframe(vec3 geom,vec3 look,float facing,float tone,vec3 meters,float outdoor,out vec3 diffuse,out vec3 direct){
    vec3 a=vec3(.0);vec3 b=vec3(.0);
    vec3 lit=mix(vec3(1.212,.824,.456),vec3(1.36,1.106,.808),outdoor);
    vec3 sky=mix(vec3(.228,.197,.173),vec3(.28,.398,.551),outdoor);
    vec3 bed=mix(vec3(.189,.102,.045),vec3(.145,.121,.046),outdoor);
    float graze=pow(1.-facing,3.1);
    float sunlit=sat(dot(geom,light));
    float arc=sat(.5+.49*geom.y);
    vec3 soft=sky*(.327+.681*arc)+bed*(1.-arc*.86);
    vec3 r=reflect(-look,geom);
    if(mat==1){
        float code=floor((uv.x+.14)/9.);
        float x=uv.x-9.*code;
        float y=uv.y;
        float lip=g((y-.021)/.035)+g((y-.984)/.021);
        float overlap=g((x-3.635)/.055);
        float cordshade=g((y-.041)/.036)+g((y-.963)/.041);
        float wavex=x*1098.64+.118*nz(uv*171.)+.43*sin(y*14.);
        float wavey=y*491.7+.114*nz(uv*117.)+.63*sin(x*8.7);
        float threads=.235*twine(wavex)+.21*twine(wavey);
        float err=weave(vec2(x*17.72,y*22.3)+code);
        float slub=weave(vec2(uv.x*9.81,uv.y*161.082));
        float fault=weave(vec2(uv.x*168.372,uv.y*11.3));
        float around=saw((x-.013*y)*39.371);
        float stitch=g(around/.187)*(g((y-.069)/.009)+g((y-.943)/.008));
        float puncture=g((around-.181)/.047)*(g((y-.069)/.0083)+g((y-.943)/.0091));
        float age=.889+.176*err+.116*slub+.087*fault+threads-.099*overlap;
        float hem=1.-.511*lip-.274*cordshade-.274*puncture+.16*stitch;
        float lineout=-.114*g((y-.114)/.0043)+.118*g((y-.124)/.0067);
        lineout+=.091*g((y-.887)/.0071)-.073*g((y-.894)/.0029);
        float stain=weave(uv*vec2(11.6,19.3)+vec2(3.811,2.461));
        float joiner=g((x-3.48)/.031);
        age*=1.+lineout+.087*stain-.112*joiner;
        float mark=weave(vec2(x*4.,y*3.45)*.411);
        vec3 fibre=mix(vec3(.486,.261,.097),vec3(.85,.576,.298),sat(.56+.54*mark))*age*hem;
        fibre*=.943+.052*cos(2.44*code);
        vec3 normal0=slope(geom,threads*.24+.27*err+.24*slub+.127*stitch-.331*puncture,meters,.000312);
        float stiff=abs(dot(normal0,light));
        float glancing=pow(1.-facing,2.76);
        float crosslit=dot(normal0,light)>.0?1.:.701;
        float shade=(.073+.911*stiff)*crosslit;
        a=fibre*(soft+.071*arc)+.117*glancing*vec3(.913,.838,.711);
        b=fibre*lit*shade+vec3(.147,.097,.035)*glancing;
        float wrapped=.263*g((code-.01)/.51)*g((x-3.131)/.115)*g((y-.044)/.124);
        a*=1.-wrapped;
    }else if(mat==0){
        float trail=uv.y+weave(vec2(uv.x*3.56,uv.y*.49))*.162;
        float grain1=uv.x*.48+trail*4.371;
        float split=pow(sat(.517+.488*twine(grain1)),4.);
        float pulp=weave(vec2(uv.x*9.46,trail*9.77));
        float check0=weave(vec2(uv.x*52.83,trail*2.69));
        float dot0=nz(vec2(uv.x*267.34,uv.y*19.85));
        float undertone=sat(.426+.61*weave(vec2(uv.x*1.4,trail*.871)));
        float polish=1.08-.411*split+.116*twine(grain1*2.041)+.44*pulp+.128*check0+.269*dot0;
        vec3 pigment0=mix(vec3(.196,.067,.016),vec3(.478,.212,.049),undertone)*max(.11,polish);
        vec3 facet=slope(geom,.316*pulp+.188*dot0-.32*split,meters,.000173);
        vec3 ray=reflect(-look,facet);
        vec3 pane=mix(atelier(ray,.014,.11),dayref(ray),outdoor);
        a=pigment0*soft*1.242+pane*(.059+.254*graze);
        b=pigment0*lit*(.09+.802*sat(dot(facet,light)))+lit*(.31*pow(sat(dot(ray,light)),39.));
    }else if(mat==2||mat==5){
        float tau=uv.x*651.11+.711*uv.y+.072*weave(uv*vec2(243.,2.16));
        float rope=.949+.221*twine(tau)+.095*twine(tau*3.71)+.224*nz(uv*vec2(631.21,4.39));
        vec3 dyed=(mat==5?vec3(.681,.399,.157):vec3(.291,.127,.037))*rope;
        a=dyed*(soft+.078)+vec3(.145,.104,.074)*graze;
        b=dyed*lit*(.156+.746*sunlit)+vec3(.193,.136,.062)*graze;
    }else{
        float x=uv.x*412.+.627*uv.y;
        float fret=weave(vec2(uv.x*38.92,uv.y*3.816));
        float rasp=.916+.129*twine(x)+.246*fret;
        vec3 ray=reflect(-look,slope(geom,.33*fret+.152*twine(x),meters,.000056));
        vec3 chrome=mix(atelier(ray,.027,.41),dayref(ray),outdoor);
        vec3 brass=mat==4?vec3(.811,.439,.141):vec3(.478,.462,.424);
        brass*=.613+.434*rasp;
        if(mat==6)brass*=vec3(.322,.259,.216);
        a=brass*(chrome*(.785+.215*graze)+.039*soft);
        b=brass*lit*(.139*sunlit+.651*pow(sat(dot(ray,light)),16.)+3.8*pow(sat(dot(ray,light)),138.));
    }
    diffuse=a*(.691+.309*tone);direct=b*tone;
}
float eclipse(float margin){
    vec3 pos=L.xyz/L.w*.5+.5;
    float edge=2.*max(abs(pos.x-.5),abs(pos.y-.5));
    if(edge>.997||pos.z>.999||pos.z<.001)return 0.;
    float z=pos.z-margin;
    // Compare the individual depths before weighting the light.
    vec2 coord=pos.xy*2048.-.5;
    ivec2 rng=ivec2(floor(coord));
    vec2 frac=fract(coord);
    float m=0.,mass=0.;
    for(int j=-1;j<=2;j++)for(int i=-1;i<=2;i++){
        vec2 a=vec2(i,j)-frac;
        float kernel=max(.0,1.-dot(a,a)*.491);
        kernel*=kernel;
        m+=step(texelFetch(depth,rng+ivec2(i,j),0).r,z)*kernel;
        mass+=kernel;
    }
    return m*(1.-smoothstep(.94,.998,edge))/mass;
}
vec3 heaven(vec3 ray){
    float altitude=max(0.,ray.y);
    float band=exp(-altitude*4.816);
    vec3 sky=mix(vec3(.167,.327,.608),vec3(.937,.882,.734),band);
    float core=pow(sat(dot(ray,light)),19.);
    vec2 a=ray.xz/(altitude+.107);
    float seed=weave(a*1.837)+.251*weave(a*6.964)+.371*weave(a*.41);
    float cloud=smoothstep(.137,.62,seed)*(.31+.621*smoothstep(.01,.39,altitude));
    return sky+vec3(1.16,1.,.82)*cloud*.384+vec3(.974,.817,.614)*core*(1.34+3.841*pow(core,19.));
}
float gust(vec3 m,float t){
    float clock0=t/30.;
    float s=.073*m.x-.217*m.z-.916*clock0;
    return .634*sin(s+.467*sin(.723*s+.6*m.x))+.366*sin(m.x*2.11+m.z*.613+.92*clock0);
}
// @fabric
    float lam=.851,tau=.964,ib=.426,self=.089+.021*grain(uv),curl=.103*pow(1.-nv,3.),hair=.017;
// @base
    vec3 fill=vec3(.0),sun=vec3(.0);
    vec3 pt=P*12.65+vec3(-3.231,-3.97,-63.7);
    float reach=12.65*length(P-eye);
    float dark=mat==14?0.:eclipse(mat<=6?.000281:.000076);if(windowX<0.)dark=0.;
    float direct=(.164+.837*sat(dot(n,light)));
    float ha=g((pt.z+19.)/47.);
    float wind=gust(pt,abs(windowX));
    vec3 honey=vec3(1.141,.973,.641);
    if(mat==7){
// @finish
        float chart=(1.-smoothstep(.443,.499,abs(loc.x-.5)))*(1.-smoothstep(.433,.498,abs(loc.y-.5)));
        float dry=weave(pt.xz*.152)+.532*weave(pt.xz*.061)+.239*weave(pt.xz*.779);
        float sand=weave(pt.xz*2.661)+.613*nz(pt.xz*19.416);
        float runs=twine(pt.x*.172-pt.z*.214+.054*dry);
        vec3 hill=mix(vec3(.331,.208,.065),vec3(.078,.147,.049),sat(.567+dry*.919));
        hill*=.946+.21*dry+.147*runs+.17*sand;
        vec3 soil=mix(hill,pigment* pigment,chart);
        float root=1.-.83*ink*chart;
        float crown=.915+.207*sand+.079*wind;
        soil*=mix(vec3(.681,.873,.726),vec3(.973,.947,.857),sat(.413+light.x*dry+.13*sand));
        soil*=root*crown;
        fill=soil*vec3(.274,.339,.447);
        sun=soil*honey*(.257+.764*direct);
    }else if(mat==8 || mat==9 || mat==10){
        float id=uv.x;
        float u=uv.y;
        bool silk=mat==10;
        bool stem=mat==9;
        float ready=sat(.33*ha+.961*id-.251+.284*weave(pt.xz*.74));
        float grain0=weave(pt.xz*5.571)+.431*weave(pt.xy*8.74);
        float frost=.829+.177*grain0+.186*u+.057*wind;
        vec3 straw=mix(vec3(.034,.102,.006),vec3(.348,.251,.041),ready);
        float stripe=twine(u*9.4+id*15.41);
        float ridge=.48+.52*abs(dot(n,light));
        if(stem)straw=mix(straw,vec3(.276,.284,.079),.543);
        if(silk){
            straw=mix(vec3(.323,.156,.027),vec3(.813,.492,.121),sat(.193+.59*u+.441*id));
            straw*=.89+.174*stripe;
        }
        float dust=smoothstep(.513,.861,u);
        vec3 dry=straw*frost;
        float beam=sat(dot(-v,light));
        float local= .36+.47*smoothstep(.06,.82,u)+.117*id;
        float translucency=sat(.77+.26*dot(n,light));
        float rim=pow(1.-nv,1.71);
        fill=dry*vec3(.283,.336,.297)*(.487+.536*u)*(.795+.317*local);
        sun=dry*honey*(.76*ridge+.213+.513*pow(beam,4.))*translucency*local;
        sun+=vec3(1.024,.713,.373)*(silk?.362:.105)*rim*(.713+.431*id);
        sun+=vec3(.847,.671,.388)*pow(sat(dot(reflect(-v,n),light)),19.)*(silk?.407:.153)*dust;
        if(silk && id>2.){
            vec3 petal=id<3.?vec3(.927,.839,.691):vec3(.497,.095,.153);
            fill=petal*vec3(.281,.351,.491);
            sun=petal*honey*ridge;
        }
    }else if(mat==11 || mat==12){
        float detail=weave(pt.xz*2.341)+.631*weave(pt.xy*.826)+.37*weave(pt.zy*7.13);
        float leaf=sat(.281+.427*uv.x+.127*detail);
        vec3 wood=mat==12?vec3(.119,.057,.023):mix(vec3(.063,.079,.011),vec3(.177,.252,.074),leaf);
        float cushion=mat==12?.864+.214*detail:.276+.284*uv.y+.38*sat(n.y*.574+.5);
        vec3 colour=wood*max(.176,.837+.757*detail)*max(.23,cushion);
        colour+=vec3(.038,.058,.074)*.262;
        fill=colour*vec3(.21,.319,.41);
        sun=colour*honey*direct;
    }else if(mat==13){
        if(uv.x<.958)n=normalize(N);
        vec3 beam=normalize(light);
        float core=sat(dot(beam,-v));
        float meridian=abs(dot(v,n));
        float edge=pow(1.-sat(meridian),2.914);
        float sheen=pow(sat(dot(n,normalize(beam+v))),35.);
        float stem=sat(1.-smoothstep(.96,1.14,uv.x));
        bool glume=uv.x>3.81&&uv.x<4.91;
        bool husk=uv.x>=8. && uv.x<=9.1;
        bool node=uv.x>10.78;
        float layer=sat(uv.x*1.267);
        float collar=uv.x-11.;
        float l0=uv.y*7.637+uv.x*3.267;
        float growth=uv.y*2.69+.46*sin(1.324*uv.y+.16*uv.x*21.1)+.093*nz(vec2(uv.x*83.,uv.y));
        float ridges=.49*twine(growth)+.434*twine(growth*3.086)+.163*twine(l0*4.863);
        float veins=weave(uv*vec2(48.91,9.433))+.34*weave(uv.yx*vec2(3.132,137.8));
        float fleck=g((veins-.539)/.061);
        float knee=g((uv.x-.521)/.026);
        float rusk=.94+.111*ridges+.166*veins-.079*fleck;
        vec3 albedo=mix(vec3(.157,.129,.037),vec3(.581,.295,.046),layer);
        if(glume){
            float m=uv.x-4.;
            float shell=1.-.269*g((m-.083)/.129)+.239*g((m-.39)/.122);
            rusk*=shell*(.812+.171*abs(uv.y)+.226*g(uv.y/.139)+.156*twine(uv.y*3.12+m*.141));
            albedo=mix(vec3(.249,.071,.009),vec3(.87,.48,.088),sat(.54+veins*.69-m*.322));
        }else if(husk){
            albedo=mix(vec3(.198,.213,.029),vec3(.433,.241,.057),sat(uv.x-8.+abs(uv.y)*.16));
            rusk*=.941+.19*g(uv.y/.073)+.09*twine(uv.y*16.);
        }else if(node){
            albedo=vec3(.421,.134,.018);
            rusk*=.947-.463*g((collar-.007)/.00081)+.44*g((collar-.0042)/.00069);
        }else if(uv.x>5.78&&uv.x<6.56){
            albedo=vec3(.861,.513,.091);
        }
        float transmission=pow(core,2.31);
        float through=.131+.486*transmission;
        float shade=sat(dot(n,light));
        float rim=smoothstep(.0,.471,dot(light,n)+.217)*edge;
        fill=albedo*rusk*vec3(.287,.244,.217)*(.64+.361*layer);
        sun=albedo*rusk*vec3(1.174,.976,.621)*(through+.873*shade);
        sun+=vec3(1.221,.966,.427)*(sheen*(.786+.127*veins)+rim*(.632+1.726*core+.247*ridges));
        if(stem>.51){
            // Parallel compressed fibre and shallow grooves are fixed to the
            // stem. The grazing light follows the changing half-vector.
            float a=uv.y*9.231+.412*weave(uv.yx*vec2(1.342,17.17))+.047*sin(uv.x*37.92)+.075*weave(uv*vec2(32.,3.87));
            float flute=.75*twine(a)+.39*twine(a*3.686);
            float pores=smoothstep(.327,.524,weave(uv*vec2(433.2,13.62)));
            float speck=weave(uv*vec2(99.,13.97));
            vec3 strip=vec3(.994,.767,.441);
            float litSide=smoothstep(-.103,.252,dot(n,light));
            float rim0=pow(sat(1.-meridian),1.93)*litSide;
            float bright=g((meridian-.271-.015*flute)/.147)*smoothstep(-.07,.164,dot(n,light));
            float bruise=smoothstep(.251,.51,weave(uv*vec2(88.2,18.07))+.226*twine(a*.63));
            float lenticel=weave(uv*vec2(748.,31.6))+.263*weave(uv.yx*vec2(9.71,587.8));
            float coir=max(.17,1.+.342*flute+.386*speck-.247*pores-.176*bruise+.249*lenticel);
            fill*=coir*.931;
            sun*=coir*(.751+.208*litSide);
            sun+=strip*(1.88*rim0+1.153*bright)*(.95+.37*flute+.16*speck);
            fill+=strip*(.45*rim0+.304*bright+.031*edge*litSide);
        }
        if(stem>.51){
            float muted=smoothstep(.02,.61,-dot(normalize(N),light));
            sun*=1.-.41*muted;
            fill+=vec3(.036,.026,.013)*muted;
        }
        float silk=glume?.14:.411;
        sun+=vec3(.783,.451,.089)*silk*transmission*(1.162+.229*ridges);
    }else if(mat==14){
        fill=heaven(-v);
    }else{
        airframe(n,v,nv,1.-.91*dark,P*12.65,1.,fill,sun);
    }
    if(mat!=14){
        float distanceAir=1.-exp(-reach*(mat==11?.00581:.00254));
        vec3 air=mix(vec3(.246,.364,.537),vec3(.674,.704,.741),smoothstep(157.,491.,reach));
        float decay=(1.-.353*dark);
        if(mat>=7){
            fill*=decay;
            sun*=1.-.973*dark;
        }
        fill=mix(fill,air,distanceAir);
        sun*=1.-distanceAir;
    }

