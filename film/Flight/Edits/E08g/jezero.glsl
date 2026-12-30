// @helpers
const float cycle=6.28318530718;
float gauss(float x){return exp(-x*x);}
float speck(vec2 p){return grain(p)-.5;}
float lace(vec2 p){return speck(p)+.49*speck(p*2.483+.71)+.227*speck(p*6.112-1.576);}
float comb(float x){return cos(cycle*x)*(1.-smoothstep(.19,.641,fwidth(x)));}
float maskShadow(float bias){
    vec3 d=L.xyz/L.w*.5+.5;
    float bound=max(abs(d.x-.5),abs(d.y-.5));
    if(bound>.497||d.z>.998||d.z<.002)return .0;
    vec2 pix=d.xy*2048.-.5;
    ivec2 r=ivec2(floor(pix));
    float z=d.z-bias;
    float mass=.0,amount=.0;
    for(int i=-1;i<=2;i++)for(int j=-1;j<=2;j++){
        vec2 a=vec2(i,j)-fract(pix);
        float b=max(.0,1.-.323*dot(a,a));
        mass+=b*b;
        amount+=b*b*step(texelFetch(depth,r+ivec2(i,j),0).r,z);
    }
    return amount*(1.-smoothstep(.468,.497,bound))/mass;
}
vec3 relief(vec3 q,float z,vec3 n,float force){
    vec3 a=dFdx(q),b=dFdy(q);
    vec3 i=cross(b,n),j=cross(n,a);
    float prod=dot(a,i);
    vec3 der=(i*dFdx(z)+j*dFdy(z))*sign(prod)/(1.e-8+abs(prod));
    return normalize(n-force*der/(1.+length(der)*force));
}


const vec3 raised=vec3(.0,1.,.0);
const vec3 cold=vec3(.641,.773,1.041);
const vec3 bond=vec3(.931,.384,.077);
const vec3 polar=vec3(.894,.951,1.083);
const vec3 day=vec3(1.2,1.013,.841);
float bar(float x){return abs(fract(x+.5)-.5);}
float safe(float u){return 1.-smoothstep(.17,.561,fwidth(u));}
float felt(float v0,float n){return max(.0,.5+.5*cos(cycle*v0))*safe(v0);}
float wave(float f){return sin(f)*(1.-smoothstep(.96,3.17,fwidth(f)));}
float timing(float q){return q-1551.*floor((q-4070.)/1551.);}
float variant(float q){return floor((q-4070.)/1551.);}
vec3 reflected(vec3 r,float rough,float t){
    // Long white catch from the far rim and dark strip of the deck.
    // A narrow orange source behind the moving fold.
    float sky=smoothstep(-.24,.11,r.y);
    float panel=smoothstep(.083,.19,r.y-.36*r.x+.16*r.z);
    float hood=gauss((r.y-.057-.37*r.z)/(.11+.21*rough));
    float mullion=gauss((r.z+.61*r.x-.173)/(.021+.11*rough));
    float line0=gauss((r.y-.46*r.x+.817*r.z-.417)/(.039+.073*rough));
    float lucent=gauss((r.x+.771-.32*r.z)/(.146+.113*rough));
    float filament=gauss((r.x+.031*r.y-.227-.063*sin(t*.091))/(.036+.091*rough));
    float bar0=gauss((r.y-.661-.34*r.x)/(.107+.07*rough));
    vec3 room=mix(vec3(.337,.114,.041),vec3(.691,.531,.411),sky);
    room*=1.-.49*panel;
    room+=vec3(.946,.991,1.171)*(.474*hood+.343*line0+1.24*line0*mullion+.136*bar0+.627*bar0*lucent);
    room+=day*.76*filament*(.14+.871*hood);
    room+=bond*(.37*lucent+.117*mullion);
    return room;
}

// @fabric
    float frame=timing(windowX);
    bool off=variant(windowX)>2.5;
    float paper=smoothstep(4211.,4296.,frame);
    float amber=1.-smoothstep(.37,.669,abs(uv.y));
    float rough=lace(uv*vec2(13.71,89.7));
    float wet=lace(uv*vec2(36.,247.6));
    vec3 Nf=relief(P*31.25,.0000374*wet+.000056*rough,n,.683);
    vec3 ray=reflect(-v,Nf);
    float rim=pow(sat(1.-nv),2.1);
    float card=gauss((ray.y-.132*ray.x-.513)/.048);
    float lip=gauss((ray.z+.331*ray.y-.167)/.153);
    float second=gauss((ray.x+ray.y*.77+.543)/.037);
    float grazing=smoothstep(.34,.879,1.-nv);
    float lam=off?.0:.911;
    float tau=.286+.23*rim+.054*rough+.029*wet+.062*amber;
    float ib=.231+.18*grazing+.03*rough;
    float self=.018+.014*rough+.024*card+.018*second;
    float curl=.036*rim+.243*card*lip+.14*lip*second+.032*lip;
    float hair=.013*grazing;
    hair*=off?.0:paper;
    self*=paper;
    curl*=paper;

// @base
    float frame=timing(windowX);
    float test=variant(windowX);
    float show=test==1.?.0:1.;
    vec3 m=P*1000.;
    float dist=1000.*length(eye-P);
    float facing=sat(dot(n,light));
    vec3 ray=reflect(-v,n);
    float graze=pow(sat(1.-nv),2.);
    float skirt=frame<4577.5?1.:.0;
    float sh=mat==14||test==2.?.0:maskShadow(mat==0?.00000067:(.0000047+.000012*(1.-facing))*(skirt>.5?1.:4.));
    float reveal=smoothstep(4212.,4267.,frame);
    float tint0=smoothstep(4291.,4381.,frame);
    float gleam=sat(dot(ray,light));
    float near0=1.-smoothstep(61.,461.,dist);
    vec3 sky=reflected(ray,.37,frame);
    vec3 fill=vec3(.0),sun=vec3(.0);
    if(mat==1||mat==6||mat==9||mat==12){
// @finish
        vec4 pigment0=mix(vec4(.437,.371,.411,.217),vec4(ink,pigment),show);
        float bias0=pigment0.r-.419;
        float hot=pigment0.g-.481;
        float dry=pigment0.b-.397;
        float wet=pigment0.a-.31;
        if(mat==1){
            vec2 yarn=vec2(uv.y+24.,uv.x);
            float seed=lace(yarn*44.31)+.14*lace(yarn*91.371);
            float turn=lace(yarn*8.417);
            float dye=lace(yarn*vec2(2.619,6.713));
            float mark0=comb(yarn.x*71.43-yarn.y*12.3+.131*turn);
            float speckle=lace(yarn*311.);
            float g=.00038*bias0-.00013*hot+.00008*mark0+.00011*seed+.00014*dry;
            vec3 bent=relief(P*31.25,g,n,.663);
            float hand=sat(.442+.371*dry+.173*seed+.467*hot+.071*speckle);
            float fleck=.791+.441*bias0+.167*seed+.134*speckle+.057*turn+.067*mark0;
            vec3 cotton=mix(vec3(.747,.347,.063),vec3(1.14,.931,.547),hand);
            cotton=mix(cotton,vec3(.513,.174,.047),sat(.21*wet+.167*dye));
            cotton*=fleck;
            float lift=sat(.31*bent.x+.48*bent.y+.84*bent.z);
            fill=cotton*vec3(.941,.806,.541)*(.263+.347*lift+.213*graze);
            fill+=sky*.136*graze;
            float scrape=gauss((dot(bent,v)-.73)/.247);
            fill+=vec3(1.041,.737,.298)*scrape*(.061+.054*turn+.073*dry);
            sun=cotton*day*(.084+.721*sat(dot(light,bent)))+.237*pow(sat(dot(reflect(-v,bent),light)),31.);
        }else if(mat==6){
            vec2 a=vec2((uv.y+8.)/.709,uv.x/1.761);
            float crumple=lace(a*vec2(3.71,18.46)+.071*bias0);
            float scratch=lace(a*vec2(19.,284.31)+.351*hot);
            float damp=lace(a*vec2(11.4,51.1)+1.71*dry);
            float chip=lace(a*vec2(147.31,461.13)+.471*scratch);
            float grain0=.000146*crumple+.000074*scratch+.000019*chip+.000276*bias0+.000137*wet+.00011*hot;
            vec3 bn=relief(P*31.25,grain0,n,.81);
            vec3 r=reflect(-v,bn);
            vec3 room=reflected(r,.07,frame);
            float strand0=gauss((r.y+.46*r.z-.661*r.x-.371-.114*hot)/.041);
            float split=gauss((r.z+.617*r.x-.141*r.y+.071*hot)/.024);
            float flare=gauss((r.x+.47*r.z-.84)/.016);
            float shadow=gauss((a.y+1.314+.231*a.x)/.217);
            float bubble=gauss((bias0-.176)/.067)*smoothstep(-.167,.19,dry+.41*scratch);
            float enamel=.941+.114*wet+.074*crumple+.076*scratch+.171*hot+.078*chip;
            vec3 mica=mix(vec3(.317,.063,.011),vec3(.927,.289,.031),sat(.417+.41*wet+.613*dry+.431*hot+.114*crumple));
            mica=mix(mica,vec3(.497,.174,.021),shadow);
            mica*=enamel*(1.+.37*bias0+.14*bubble);
            vec3 sheen=mix(vec3(.998,.621,.337),vec3(1.13,.979,.847),sat(.271+graze));
            fill=mica*(.237+.271*sat(dot(bn,vec3(.63,-.244,.741)))+.153*graze);
            fill+=mica*room*(.41+.214*damp);
            fill+=room*sheen*(.163+.47*graze+.094*hot+.061*bubble);
            fill+=sheen*(.15*strand0+.141*split+.37*flare)*(.91+.183*damp+.37*crumple);
            sun=mica*day*(.117+.847*sat(dot(bn,light)))+sheen*2.47*pow(sat(dot(r,light)),77.);
            // A long crease takes up the last point in the night sky.
            float tr=smoothstep(4218.,4274.,frame);
            float x=-4.067+2.276*tr;
            float nearFold=gauss((a.y+.851-.216*tr+.041*sin(a.x*2.7))/.026);
            float glid=gauss((a.x-x)/(.038+.134*tr))*nearFold;
            fill+=vec3(1.647,.914,.284)*glid*(1.-smoothstep(4261.,4294.,frame));
        }else if(mat==9){
            vec2 m0=vec2((uv.y-8.)/.0201+255.,uv.x/.103);
            float small=lace(m0*.293)+.376*lace(m0*1.731);
            float tooth=lace(m0*vec2(1.71,3.41))+.417*lace(m0*6.14);
            float fold=hot+.411*bias0-.197*wet+.068*small;
            float ruck=.0043*fold+.00121*dry+.000761*small+.000314*tooth;
            vec3 bn=relief(P*31.25,ruck,n,.91);
            vec3 r=reflect(-v,bn);
            vec3 alloy=mix(vec3(.847,.329,.056),vec3(1.012,.727,.197),sat(.517+.481*wet+.671*hot+.141*small));
            alloy*=.881+.207*bias0+.171*small+.196*tooth+.178*dry;
            float bounce=sat(dot(bn,light));
            vec3 env=reflected(r,.113,frame)+vec3(1.17,.793,.603)*gauss((r.y-.374*r.z+.143)/.119);
            env+=vec3(.367,.458,.619)*gauss((r.y-.637-.18*r.x)/.38);
            fill=alloy*env*(.621+.64*graze)+alloy*vec3(.163,.146,.124);
            sun=alloy*day*(.44*bounce+.084)+vec3(2.,1.467,.671)*pow(sat(dot(r,light)),57.);
        }else{
            // Basalt. Give different faces a cut through one family of veins.
            vec2 a=vec2((uv.y-24.)/7.41,uv.x/7.41);
            float band=a.x-.391*a.y+.187*bias0-.067*wet;
            float fault=gauss((band+.441)/.021)+.347*gauss((band+.247)/.013);
            float ore=lace(a*21.49)+.31*lace(a*37.2);
            float pits=lace(a*72.47)+.21*lace(a*149.67);
            float quartz=smoothstep(.35,.76,ore+.317*pits+.427*hot);
            float seam=lace(vec2(17.81*a.y+8.371*a.x,1.231*a.x)+.317*bias0);
            float furrow=seam*safe(19.*a.y);
            float split0=gauss((a.y+.341*a.x-.261+.061*seam-.037*bias0)/.023);
            float mineral=gauss((a.y-.271*band+.317+.13*dry)/.043);
            float fleck=step(.217,pits+.53*ore)*safe(a.y*71.);
            float bump=(.113*bias0+.064*wet+.034*ore+.019*pits+.016*quartz+.014*fault-.026*mineral+.021*furrow-.069*split0)*.001;
            vec3 b=relief(P,bump,n,.84);
            float bend=sat(dot(b,light));
            float scatter=sat(dot(reflect(-v,b),light));
            float high=sat(.391+.411*b.y+.143*ore);
            float coating=sat(.217+.461*wet+.44*dry+.71*hot+.09*furrow+.18*fault+.143*quartz);
            vec3 obsidian=mix(vec3(.032,.026,.026),vec3(.239,.111,.053),coating);
            vec3 iron=mix(vec3(.51,.207,.063),vec3(.733,.49,.237),sat(hot+.67*quartz+.217));
            float frost=sat(.361+.397*b.y-.19*coating+.031*furrow-.671*wet-.196*ore);
            vec3 tone=mix(obsidian*vec3(.697,.861,1.11),iron,frost*.417);
            float shadow0=m.y<8.&&length(m.xz)<424.?mix(.41,1.,smoothstep(-.337,1.84,m.y)):1.;
            tone*=.917+.287*dry+.147*ore+.311*pits+1.09*fault+.171*fleck+.227*quartz+.337*furrow-.57*split0;
            tone+=vec3(.117,.079,.061)*sat(mineral*.713+.14*furrow);
            fill=shadow0*(tone*(vec3(.179,.216,.279)+vec3(.213,.124,.039)*(1.-high))+.037*graze+vec3(.014,.017,.021)*high);
            sun=day*tone*(.073+.937*bend);
            sun+=vec3(1.,.794,.431)*(pow(scatter,27.)*(.036+.13*fault+.39*quartz)+pow(scatter,114.)*(.347+1.71*fleck));
        }
    }else if(mat==0){
        // Fine iron-bearing sediment. A patchwork of warm and cooler lips,
        // with dark breaks at the old delta and thin layers on the far walls.
        vec2 s=m.xz;
        vec2 k=mat2(.817,-.576,.576,.817)*s;
        float width=length(fwidth(k));
        float far0=1.-smoothstep(613.,4717.,dist);
        float lite=lace(s*.000311);
        float big=lace(s*.00071+.481*lite);
        float bare=lace(k*.00371)+.61*lace(s*.00102);
        float mark=lace(vec2(k.x*.00111,k.y*.00731)+.534*bare);
        float long0=lace(vec2(k.x*.000137,k.y*.000561)+.341*big);
        float crack=gauss((big+.063*mark+.731*lite+.241)/.071);
        float ripple=comb(.013*k.y-.00131*k.x+.461*bare+.104*mark);
        float plough=gauss((.39*lite+bare+.24*long0-.127)/.21);
        float iron=smoothstep(.036,.527,.441*big+.613*long0+.417*mark+.473*lite);
        float strut=smoothstep(.04,.21,.174*bare+.513*long0+.431*mark-.119*plough);
        vec3 terracotta=vec3(.403,.139,.049);
        vec3 oldRock=vec3(.099,.059,.047);
        vec3 dune=vec3(.667,.373,.151);
        vec3 ochre=mix(terracotta,dune,sat(.436+.741*lite+.731*big+.253*bare+.21*mark+.137*plough));
        ochre=mix(ochre,oldRock,sat(.471*strut+.241*iron+.171*crack));
        ochre*=.943+.096*ripple*(.14+.691*iron)+.107*bare+.134*mark+.093*plough;
        float verdigris=smoothstep(.01,.97,uv.x);
        ochre=mix(ochre,vec3(.791,.433,.213),.481*verdigris);
        float n0=lace(k*.0217+bare*.317);
        float n1=lace(k*.0891-.197*n0);
        float medium=lace(k*.3117)*safe(.3117*k.y);
        float scale0=smoothstep(.0,1.,width);
        float soot=smoothstep(.257,.51,n1+.437*medium+.571*n0);
        float warmth=comb(k.y*.1031+1.18*n0+.317*n1)*.5+comb(k.y*.0397-.71*bare+.321*n1)*.47;
        float zoom0=1.-smoothstep(.123,1.57,width);
        float loose=lace(s*1.77+.183*n1)*zoom0;
        float grit0=lace(s*3.137+.327*loose)*zoom0;
        float tiny=speck(s*7.71)*zoom0;
        float silt=smoothstep(.163,.52,loose+.281*grit0+.147*n0);
        float glint=smoothstep(.381,.681,grit0+.276*loose+.343*tiny);
        float pores=smoothstep(.343,.711,-grit0-.169*n0-.147*n1+.136*loose);
        float ash=lace(k*.2617-.113*n1);
        vec3 crumb=mix(vec3(.253,.137,.084),vec3(.743,.401,.213),sat(.711+.379*ash+.201*warmth-.17*soot));
        ochre=mix(ochre,crumb,.31*far0);
        ochre*=.951+.147*n0+.117*n1+.083*medium+.079*warmth-.214*soot;
        ochre*=1.+.32*loose+.231*grit0+.098*tiny+.142*silt-.32*pores+.291*glint;
        // The same sunlit tongue of fines under all three cameras.
        vec2 apron0=vec2(-.844*s.x-.537*s.y,.537*s.x-.844*s.y);
        float stripe0=apron0.y-57.*sin(apron0.x*.0064)-26.*cos(apron0.x*.0091);
        float apron=smoothstep(701.,1213.,apron0.x)*gauss((apron0.x-1908.)/1113.)*gauss((stripe0+151.*bare+32.*n0)/539.);
        ochre=mix(ochre,vec3(.743,.386,.164)*(.97+.163*mark+.118*bare+.111*warmth+.187*n1),.714*apron);
        ochre*=.947+.341*uv.x;
        float skirt0=sat(-uv.y);
        sh=max(sh,.917*skirt0);
        float clay=(.339*n0+.236*n1+.147*warmth+.212*medium+.037*silt+.053*loose+.032*grit0+.013*tiny+.049*glint-.041*pores)*.001;
        vec3 b=relief(P,clay,n,.74);
        float upper=sat(dot(b,light));
        float spec=sat(dot(reflect(-v,b),light));
        float scuff=gauss((m.y-1.7)/2.1);
        float v0=sat(.517+.371*upper+.341*n1);
        float toe=length(s-vec2(280.293354,316.893548));
        float pocket=gauss(toe/7.117)*(1.-smoothstep(4545.,4556.,frame));
        float yellow=sat(.36+.415*mark+.27*tiny+.17*iron+.071*loose);
        float bed=.96+.041*sat(dot(n,raised))-.314*pocket-.17*sh*apron;
        vec3 under=mix(vec3(.187,.187,.233),vec3(.241,.214,.211),yellow);
        fill=ochre*under*bed+vec3(.013,.014,.016)*v0;
        sun=ochre*day*upper*bed;
        sun+=vec3(.71,.517,.431)*pow(spec,61.)*(.081+.491*glint+.047*tiny+.131*pores);
        if(uv.y>.37){
            float d=uv.y;
            vec3 q=P.xyz;
            float mesa=lace(q.xz*.071);
            float vein=lace(vec2((q.x-.324*q.z)*.137,q.y*.819)+.27*mesa);
            float arch=lace(vec2(q.y*.091+.316*mesa,(q.x+.473*q.z)*.051));
            float strip0=comb(.57*q.y+.371*mesa+.061*vein);
            float s=gauss((.61*arch-.411*mesa+.073*vein+.064)/.17);
            vec3 basalt=mix(vec3(.141,.064,.047),vec3(.397,.157,.074),sat(.397+.461*arch+.193*mesa+.311*vein+.121*strip0));
            basalt*=.917+.141*uv.x+.164*vein+.28*arch-.219*s+.217*mesa;
            fill=basalt*vec3(.516,.491,.471);
            sun=basalt*day*facing;
        }
    }else if(mat==2){
        // Fibres swing over centre in each of two plies. To keep the
        // rotor legible, confine a small polished line to the leading edge.
        bool wing=uv.x>=899.&&uv.x<1599.;
        bool leg=uv.x>1712.;
        vec2 tex0=vec2(uv.x,uv.y);
        if(wing)tex0.y*=83.;
        if(leg)tex0.y*=4.61;
        vec2 fibre=mat2(.691,.723,-.723,.691)*tex0;
        vec2 c0=fibre*.541;
        float l=lace(fibre*vec2(.71,.37));
        float tick=lace(fibre*1.37);
        float q=cos(cycle*c0.x)*cos(cycle*c0.y)*safe(c0.x)*safe(c0.y);
        float sheen=comb(fibre.x*7.3+.097*tick)*(.5+.5*q)+comb(fibre.y*7.13-.063*l)*(.5-.5*q);
        float chips=lace(fibre*4.639)+.31*lace(fibre*11.641);
        float touch=smoothstep(.173,.417,l+.391*tick+.237*chips);
        float leading=wing?gauss((uv.y-.024)/.034):.0;
        float mark=wing?gauss((uv.x-1481.1)/2.71):.0;
        float glaze=gauss((ray.y+.317*ray.z-.391-.386*ray.x)/.127);
        float bright=gauss((ray.x-.411*ray.z-.272)/.054);
        float band=gauss((ray.y-.471+.241*ray.x)/.371);
        vec3 fibre0=mix(vec3(.007,.011,.017),vec3(.041,.051,.057),sat(.367+.261*l+.149*tick+.26*touch+.391*q));
        fibre0*=.979+.151*chips+.121*sheen+.071*l;
        vec3 hard=mix(cold,day,.413+.271*touch);
        vec3 mat0=wing?vec3(.713,.793,1.01):vec3(.841,.89,1.);
        fill=fibre0*mat0*(.517+.517*sat(n.y)+.49*touch);
        fill+=sky*(.047+.096*graze+.009*q+.017*sheen)*(leg?.63:1.);
        fill+=hard*(.079*glaze+.083*bright+.023*band+.104*graze)*(.81+.137*tick+.227*q+.151*sheen);
        sun=day*fibre0*(.071+1.163*facing)+.763*hard*pow(gleam,37.);
        if(wing){
            float take=gauss((frame-4450.)/9.3)+gauss((frame-4479.)/10.67);
            fill+=day*(leading*(.093+.391*glaze+.137*band)+.053*mark);
            fill+=day*take*leading*(.11+1.71*bright+.139*band);
            sun+=day*(.121*leading+.041*mark)*facing;
        }
        if(leg){
            float dust=gauss((uv.x-2104.)/22.3);
            float brush=smoothstep(.06,.641,tick+.26*chips);
            float wrap=comb((tex0.x+tex0.y*.56)*1.941+.071*chips);
            vec3 red=vec3(.311,.131,.054);
            fill=fill*(.67+.217*brush+.086*wrap)+dust*red*(.119+.267*brush);
            sun=sun*(.817+.091*wrap)+red*dust*brush*facing*.617;
        }
    }else if(mat==3||mat==4||mat==11){
        float metal=mat==3?1.:.0;
        float seed=lace(uv*2.714+.17*lace(uv*.637));
        float pit=lace(uv*13.18)+.417*lace(uv*41.);
        float band=comb(uv.x*3.86-.147*seed+.071*pit);
        float edge=gauss((ray.y-.31*ray.x-.537)/.123);
        float c=gauss((ray.x-.516*ray.z+.437)/.061);
        vec3 k=mix(vec3(.017,.023,.026),vec3(.181,.209,.248),metal);
        k*=.871+.18*seed+.114*pit+.064*band;
        fill=k*(.417+.427*sat(n.y))+.043*sky;
        fill+=sky*(.034+.699*metal)*(.432+.787*graze);
        fill+=polar*(.174*c+.437*edge+.391*graze)*(.097+.91*metal);
        sun=day*k*facing+polar*pow(gleam,67.)*(.146+1.97*metal);
        if(mat==11){fill*=.247;sun*=.14;}
    }else if(mat==5){
        float thread=lace(uv*vec2(11.81,7.31));
        float fine=lace(uv*vec2(56.7,29.31));
        float twist=comb(uv.x*8.433-uv.y*.391+.067*thread);
        float fleck=sat(.416+.37*thread+.681*fine+.133*twist);
        float high=gauss((ray.y+.171*ray.z-.27)/.261);
        vec3 silk=mix(vec3(.683,.579,.41),vec3(.974,.991,.96),sat(.417+.641*fleck));
        silk*=.947+.059*thread+.117*fine+.126*twist;
        fill=silk*(cold*.197+day*.113+.264*sat(dot(n,normalize(vec3(-.513,-.34,.913))))+.171*graze+.181*high);
        fill+=sky*.11;
        sun=silk*day*(.127+.697*facing)+.17*polar*pow(gleam,17.);
    }else if(mat==7){
        float lay=lace(uv*vec2(1.619,3.417))+.527*lace(uv*vec2(5.714,16.314));
        float focus=gauss((ray.z+.113*ray.x-.781)/.271);
        vec3 blue=mix(vec3(.004,.066,.167),vec3(.011,.197,.467),sat(.471+.176*lay+.41*graze));
        fill=blue*(.579+.351*focus)+sky*.137+.116*graze*polar;
        sun=blue*day*facing+.217*polar*pow(gleam,63.);
    }else if(mat==8){
        float filler=lace(uv*vec2(13.,23.));
        float light0=gauss((ray.x-.591*ray.y-.537)/.193);
        vec3 cement=mix(vec3(.137,.151,.17),vec3(.467,.511,.556),sat(.631+.171*filler));
        fill=cement*(.313+.321*sat(n.z)+.17*sat(n.y))+.164*sky+.197*light0+.071*graze;
        sun=cement*day*facing+.671*pow(gleam,57.);
    }else if(mat==10){
        vec2 k=uv;
        bool under=k.y< -137.;
        if(abs(k.y)>137.)k.y-=317.*sign(k.y);
        float sky0=smoothstep(-.16,.413,ray.y);
        vec2 turn=mat2(.708,.708,-.708,.708)*k;
        float twill=comb(turn.x*1.47)*comb(turn.y*1.47);
        float solar0=comb(k.x*.411);
        float table=cos(3.14159265*k.x/10.06)*cos(3.14159265*k.y/10.115);
        float row=gauss(bar(k.y/40.46)/.021)+gauss(bar(k.x/40.24)/.023);
        float foil=smoothstep(.031,.86,table);
        vec3 silicon=mix(vec3(.005,.009,.022),vec3(.036,.041,.071),sat(.473+.494*table+.213*foil+.14*twill+.172*solar0));
        if(under)silicon*=vec3(.831,.821,.647);
        fill=silicon*(.861+.383*solar0+.227*twill+.337*foil);
        fill+=sky*(.036+.046*sky0+.071*graze+.061*row);
        sun=silicon*day*facing+.27*pow(gleam,47.);
    }else if(mat==13){
        if(uv.x>47.){
            float n0=round((uv.x-55.)/12.);
            float glide=1.-smoothstep(4218.,4261.+n0*3.87,frame);
            float h=length(vec2(uv.x-55.-n0*12.,uv.y));
            float spot=.853*gauss(h/.741)+.043*gauss(h/2.12)+.53*gauss(h/.343);
            fill=glide*mix(vec3(.671,.851,1.32),vec3(1.146,.926,.664),smoothstep(4176.,4219.,frame))*spot;
            fill+=reveal*vec3(.207,.071,.013)*(.417+.611*sat(n.z));
            sun=vec3(.0);
        }else{
            fill=vec3(.014,.021,.032)+sky*(.091+.317*graze);
            sun=polar*pow(gleam,123.);
        }
    }else if(mat==14){
        // Quiet warm sky. No night, blue rim or second star in this shot.
        float sunward=sat(dot(-v,light));
        float elevation=sat(-v.y);
        float belt=1.-exp(-elevation*6.37);
        float upper=pow(elevation,.47);
        vec3 vault=mix(vec3(.941,.557,.334),vec3(.533,.304,.196),upper);
        vec3 atmosphere=mix(vec3(1.013,.651,.446),vault,belt);
        float haze=lace(vec2(-v.x*3.41+v.z*1.31,-v.y*27.41-.437*v.x));
        float shear=lace(vec2(v.x*9.713-v.z*7.34,v.y*76.41+.781*v.x));
        float glint=pow(sunward,21.);
        float nearSun=pow(sunward,211.);
        fill=atmosphere*(1.+.046*haze+.019*shear);
        fill+=vec3(.137,.127,.141)*pow(1.-elevation,3.)+.47*vec3(.671,.791,1.)*glint;
        fill+=vec3(.513,.617,.791)*nearSun+3.*pow(sunward,2209.);
    }
    if(mat!=14){
        sun*=1.-.978*sh;
        fill*=1.-.141*sh;
        // Coherent aerial perspective from the toe out to the second rim.
        float path=length(P-eye);
        float falloff=max(.0,path-1.34);
        float horizon=uv.y>.37&&mat==0?.013:.0171;
        float depth0=falloff*(.00079+.00147*exp(-.0021*falloff));
        float dust=1.-exp(-depth0);
        float warm=pow(sat(dot(-v,light)),17.);
        vec3 fog=mix(vec3(.826,.471,.287),vec3(.941,.642,.471),smoothstep(84.,1261.,path));
        fog+=vec3(.191,.177,.183)*warm;
        sun*=1.-dust;
        fill=mix(fill,fog,dust);
    }
