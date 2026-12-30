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
// @fabric
    float lam=.882,tau=1.026,ib=.577,self=.072+.023*grain(uv),curl=.106*pow(1.-nv,3.),hair=.017;
// @base
    vec3 fill=vec3(.0),sun=vec3(.0);
    vec3 mm=P*100.+vec3(124.,23.,-49.);
    vec3 pin=(mm-vec3(214.,61.3,-75.9))*.02;
    float shade=castAt(.216);
    float sill=.823+.177*g((mm.x+.16*mm.z-77.)/97.);
    float spotted=.801+.211*g((mm.z+mm.x*.421+13.)/85.)-.153*g((mm.z-.371*mm.x-25.)/13.);
    float warm=spotted*sill;
    if(mat==7){
// @finish
        float art=ink;
        float rouge=pigment.r;
        float scraping=pigment.g;
        float tooth=pigment.b-.499;
        vec2 l=uv.yx;
        float rag=weave(l*.176)+.51*weave(l*.653)+.31*weave(l*2.396);
        float fine=weave(l*vec2(4.861,8.31))+.131*nz(l*19.);
        float trace=weave(l*vec2(.846,4.443))+.412*weave(l*vec2(2.806,.584));
        float laid=.61*twine(.773*l.y+.049*rag)+.357*twine(2.117*l.y+.071*rag);
        float nick=uv.y+12.-48.-.16*uv.x;
        float crease=g(nick/.34)-.4*g((nick-.41)/.45);
        float line0=g(saw((l.x+.14*rag)/26.)/.012);
        float toothy=1.+.141*tooth+.12*rag+.089*fine+.049*trace+.024*laid+.038*line0-.16*crease;
        vec3 pulp=mix(vec3(.529,.341,.183),vec3(.84,.679,.476),sat(.566+.326*rag));
        vec3 paper=pulp*toothy;
        float col=art+.061*tooth*art+.052*fine*art;
        float gloss=.17*fine+.118*laid+.394*tooth-.39*art+.071*line0-.31*crease;
        vec3 facet=slope(n,gloss,mm,.056);
        vec3 black=mix(vec3(.041,.023,.013),vec3(.016,.014,.012),sat(.61+art+tooth));
        float smear=1.-pow(max(.0,1.-col),1.516);
        paper=mix(paper,vec3(.362,.077,.021)*toothy,sat(rouge*1.117));
        paper=mix(paper,black,sat(smear));
        paper+=.27*scraping*vec3(.912,.834,.697);
        float graphite=.119*pow(sat(dot(reflect(-v,facet),normalize(vec3(.397,.875,.292)))),13.)*smear;
        fill=paper*vec3(.316,.306,.298)*(.71+.29*shade)+graphite*vec3(.619,.713,.872);
        sun=paper*vec3(1.05,.794,.51)*(.162+.747*sat(dot(facet,light)))*shade;
    }else if(mat==8){
        float fibre=nz(uv*2.913);
        vec3 earth=vec3(.431,.267,.129)*(.757+.16*fibre);
        fill=earth*.23;sun=earth*vec3(.54,.483,.367)*shade;
    }else if(mat==10){
        float d=mm.y+mm.x*.121;
        float rim=1.-smoothstep(117.,293.,abs(mm.x-385.));
        float pane=1.-smoothstep(116.,271.,abs(d-212.));
        float card=(1.-.71*g((d-232.)/13.1))*(1.-.656*g((mm.x-448.)/23.));
        float dust=grain(mm.xy*vec2(.076,.00321))-.47;
        vec3 lilt=mix(vec3(.057,.025,.013),vec3(.18,.074,.037),sat(1.34-abs(mm.y-35.)/91.));
        float veil=.674+.237*weave(mm.xy*.01428)+.243*weave(mm.xy*.00316);
        float join=g((d-68.)/16.);
        fill=lilt*(.567+.27*dust)+rim*pane*card*veil*vec3(1.183,.859,.529)*(.92-.581*join);
    }else if(mat==9){
        vec2 r=uv*vec2(.06,.012);
        float bend=weave(r*.248)+.317*weave(r*1.83);
        float knot=weave(vec2(r.y*.35,r.x*.137))+.381*weave(r.yx*.45);
        r.x+=.561*bend+.15*knot;
        float pore=weave(r*vec2(12.3,2.28))+.34*weave(r*vec2(42.,7.12));
        float join=g(saw((mm.z+47.44)/176.)/.004);
        float growth=twine(r.x+.721*bend);
        float flux=weave(vec2(r.x*.97,r.y*.334));
        float hue=sat(.492+.595*flux+.47*knot);
        vec3 amber=mix(vec3(.044,.011,.005),vec3(.261,.073,.019),hue);
        amber*=max(.119,.976+.38*pore+.12*growth-.859*join);
        vec3 facet=slope(n,pore+.173*growth,mm,.033);
        float rim=pow(1.-nv,2.16);
        vec3 gloss=atelier(reflect(-v,facet),.231,.97);
        fill=amber*.232+gloss*(.025+.12*rim);
        sun=amber*shade*vec3(.916,.647,.376);
    }else{
        airframe(n,v,nv,shade,pin,.0,fill,sun);
        if(mat==1 && uv.x<3.83){
            float loaded=smoothstep(1517.,1538.,windowX);
            float dist=uv.x/3.71-.848+.213*uv.y-.036*loaded+.0097*cos(uv.y*5.);
            float contact=g((dist+.043)/.025)*sin(uv.y*3.14159)*(1.-loaded);
            fill*=1.-.366*contact;sun*=1.-.436*contact;
        }
    }
    fill*=.911+.081*warm;
    sun*=warm;

