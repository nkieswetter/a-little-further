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
    vec3 room=mix(vec3(.173,.077,.041),vec3(.331,.433,.584),sky);
    room*=1.-.81*panel;
    room+=vec3(.946,.991,1.171)*(.474*hood+.343*line0+1.24*line0*mullion+.136*bar0+.627*bar0*lucent);
    room+=day*.76*filament*(.14+.871*hood);
    room+=bond*(.37*lucent+.117*mullion);
    return room;
}

float spark(float h){
    return .853*gauss(h/.741)+.043*gauss(h/2.12)+.53*gauss(h/.343);
}
float glints(vec3 p,float t){
    // A small bank of pin lights projected onto the tape from one
    // stationary point. No cutout geometry. Calibrated on BrightSpot
    // and the seven incident directions in NightRun, at the instant of
    // handover. When the eye moves they stay on the actual creases.
    vec4 q=vec4(p,1.);
    vec2 ray=vec2(dot(q,vec4(7.89487489,-.61348562,-2.23071848,1.04953812)),
                  dot(q,vec4(3.77281172,9.02939915,10.86935443,.95515229)));
    float z=dot(q,vec4(-.11194033,.78314596,-.61167946,.39441310));
    vec2 xy=vec2(960.,540.)+vec2(960.,-540.)*ray/max(.001,z);
    float h=spark(length(xy-vec2(620.082,494.118))/1.63);
    h+=spark(length(xy-vec2(1269.015,609.728))/1.79);
    h+=spark(length(xy-vec2(1497.354,740.482))/1.115);
    h+=spark(length(xy-vec2(832.776,883.476))/.89);
    h+=spark(length(xy-vec2(457.221,376.242))/1.115);
    h+=spark(length(xy-vec2(1018.406,319.873))/.814);
    h*=1.-smoothstep(4226.,4256.,t);
    float step0=smoothstep(4219.,4248.,t);
    float slide=smoothstep(4221.,4258.,t);
    float s=2.514+9.21*step0;
    vec2 pos=xy-vec2(1066.735,594.882)-slide*vec2(491.,-337.);
    pos-=vec2(.0,41.14*sin(3.76*slide));
    h+=spark(length(pos)/s)*(1.-smoothstep(4233.,4258.,t));
    return h;
}


// Flattened air pockets in the gum. Each is displaced with its
// neighbours along a pressure line. Return thin meniscus and shade.
vec3 blister(vec2 xy,vec2 place,float r,float axis,float twist,vec3 ray){
    vec2 p=xy-place;
    p=mat2(cos(twist),-sin(twist),sin(twist),cos(twist))*p;
    p.y+=.143*p.x+.11*p.x*p.x/r;
    p/=r*vec2(axis,1.);
    float h=length(p);
    float aa=max(.086,fwidth(h)*.91);
    float show=1.-smoothstep(.21,.77,aa);
    float lip=gauss((h-.863)/aa)*show;
    float interior=(1.-smoothstep(.41,1.1,h))*show;
    float a=gauss((dot(p,normalize(vec2(-.751,.41)))+.81)/.24);
    float cap=gauss(length(p+vec2(.371,-.527))/.237);
    return vec3(lip*(.087+.437*a),interior,.42*cap*show);
}
vec3 sealedEdge(vec2 xy,vec3 ray){
    vec3 trace=blister(xy,vec2(-3.826,-2.761),.028,.721,-.471,ray);
    trace+=blister(xy,vec2(-3.746,-2.747),.011,.931,.641,ray);
    trace+=blister(xy,vec2(-3.715,-2.729),.0063,.967,.173,ray);
    trace+=blister(xy,vec2(-3.663,-2.711),.009,.871,-.114,ray);
    trace+=blister(xy,vec2(-4.576,-3.283),.015,.861,.041,ray);
    trace+=blister(xy,vec2(-4.414,-3.361),.031,1.764,-.354,ray);
    trace+=blister(xy,vec2(-3.097,-2.819),.059,1.427,.471,ray);
    trace+=blister(xy,vec2(-3.16,-2.717),.021,.613,.418,ray);
    trace+=blister(xy,vec2(-2.721,-2.241),.033,1.31,.013,ray);
    trace+=blister(xy,vec2(-2.164,-2.694),.053,1.69,-.171,ray);
    trace+=blister(xy,vec2(-1.371,-2.741),.036,.91,-.371,ray);
    trace+=blister(xy,vec2(-1.219,-2.746),.021,1.051,-.031,ray);
    trace+=blister(xy,vec2(5.661,-1.08),.119,.641,-.211,ray);
    trace+=blister(xy,vec2(5.594,-.921),.047,.81,-.171,ray);
    return trace;
}

// @fabric
    float frame=timing(windowX);
    bool off=variant(windowX)>2.5;
    float paper=smoothstep(4211.,4296.,frame);
    float amber=1.-smoothstep(.37,.669,abs(uv.y));
    float rough=lace(uv*vec2(13.71,89.7));
    float wet=lace(uv*vec2(36.,247.6));
    vec3 Nf=relief(P,.0000374*wet+.000056*rough,n,.683);
    vec3 ray=reflect(-v,Nf);
    float rim=pow(sat(1.-nv),2.1);
    float card=gauss((ray.y-.132*ray.x-.513)/.048);
    float lip=gauss((ray.z+.331*ray.y-.167)/.153);
    float second=gauss((ray.x+ray.y*.77+.543)/.037);
    float grazing=smoothstep(.34,.879,1.-nv);
    float lam=off?.0:.794;
    float tau=.168+.237*rim+.039*rough+.019*wet+.043*amber;
    float ib=.231+.18*grazing+.03*rough;
    float self=.0067+.006*rough+.039*card+.038*second;
    float lip0=gauss((ray.x+.47*ray.z-.81)/.073);
    float rain=gauss((ray.y-.43*ray.x+.114*ray.z-.271)/.039);
    float rimlet=gauss((ray.x+.417*ray.z-.219*ray.y+.163)/.057);
    float strip=gauss((ray.y+.871*ray.x-.117*ray.z-.271)/.114);
    float head=smoothstep(4305.,4347.,frame)*(1.-smoothstep(4388.,4443.,frame));
    float spec=gauss((uv.x+.317*uv.y+1.17-(frame-4352.)*.031+.037*rough)/.047);
    float stress=gauss((uv.x+.314*uv.y+1.284-(frame-4352.)*.031+.013*rough)/.247);
    self+=head*(.054*stress+.091*spec)*(.731+.269*rain);
    float curl=.093*rim+.294*card*lip+.217*lip*second+.011*lip+.114*lip0+.143*rain;
    curl+=.063*rain*lip0+.043*rain*second;
    curl+=.21*rimlet+.094*strip+head*(.47*spec+.07*stress)*(.21+.791*rimlet+.491*strip);
    float hair=.013*grazing;
    hair*=off?.0:paper;
    self*=paper;
    curl*=paper;
// @base
    float frame=timing(windowX);
    float test=variant(windowX);
    float show=test==1.?.0:1.;
    vec3 m=P*32.+vec3(57.8,468.4,53.2);
    float dist=32.*length(eye-P);
    float facing=sat(dot(n,light));
    vec3 ray=reflect(-v,n);
    float graze=pow(sat(1.-nv),2.);
    float skirt=frame<4435.5||frame>4777.5?1.:.0;
    float sh=mat==14?.0:maskShadow((.000013+.000043*(1.-facing))*(skirt>.5?1.:4.));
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
            vec3 bent=relief(P,g,n,.663);
            float hand=sat(.442+.371*dry+.173*seed+.467*hot+.071*speckle);
            float fleck=.791+.441*bias0+.167*seed+.134*speckle+.057*turn+.067*mark0;
            vec3 cotton=mix(vec3(.747,.347,.063),vec3(1.14,.931,.547),hand);
            cotton=mix(cotton,vec3(.513,.174,.047),sat(.21*wet+.167*dye));
            cotton*=fleck;
            float lift=sat(.31*bent.x+.48*bent.y+.84*bent.z);
            fill=cotton*vec3(.941,.826,.674)*(.119+.297*lift+.116*graze);
            fill+=sky*.119*graze;
            float scrape=gauss((dot(bent,v)-.73)/.247);
            fill+=vec3(1.041,.737,.298)*scrape*(.041+.041*turn+.047*dry);
            float X=(yarn.x+.84)/.2816,Y=(yarn.y-.257)/.2938;
            float underX=gauss(bar(X)/.137);
            float underY=gauss(bar(Y)/.153);
            float index0=wave(3.14159*X)*wave(3.14159*Y);
            float lay0=sat(.5+1.51*index0);
            float hollows=underX*underY;
            float flax=comb(yarn.x*77.14+yarn.y*9.173+.223*turn+.217*seed);
            float twist0=comb(yarn.y*71.17-yarn.x*11.13+.177*turn+.379*dye+.091*seed);
            float twist1=comb(34.17*yarn.y-7.73*yarn.x+.177*turn+.129*seed);
            float comb0=comb(31.07*yarn.x-9.97*yarn.y+.223*turn+.177*dye);
            float stroke=mix(.723*flax+.517*comb0,.63*twist0+.771*twist1,lay0);
            float turn0=sat(dot(bent,normalize(vec3(-.713,.751,.436))));
            float copper=gauss((dot(bent,v)-.429)/.317);
            float low=1.-.676*hollows-.17*mix(underX,underY,lay0);
            float broad=(.67+.59*turn0+.219*copper+.39*hot+.291*bias0+.197*stroke+.277*turn+.218*seed);
            fill*=max(.098,broad)*low;
            fill+=day*pow(sat(dot(bent,vec3(-.56,.481,.67))),4.)*(.119+.143*graze+.023*stroke)*low;
            fill*=1.-.611*gauss((yarn.x-4.77)/.517);
            sun=cotton*day*(.046+.793*sat(dot(light,bent)))+.237*pow(sat(dot(reflect(-v,bent),light)),31.);
        }else if(mat==6){
            // A sharp window broken up in the fold, with a soft dimmer
            // reflection behind the polymer. Keep colours in the backing.
            vec2 a=vec2((uv.y+8.)/.709,uv.x/1.761);
            float crumple=lace(a*vec2(6.1,13.71)+.21*bias0);
            float scratch=lace(a*vec2(18.31,177.13)+.617*hot);
            float damp=lace(a*vec2(19.48,27.74)+.71*dry);
            float chip=lace(a*vec2(136.54,197.46)+.471*scratch);
            float grain0=.000106*crumple+.000017*scratch+.000011*chip+.000161*bias0+.00011*wet+.00008*hot;
            vec3 bn=relief(P,grain0,n,.141);
            vec3 r=reflect(-v,bn);
            vec3 room=reflected(r,.137,frame);
            float dark=smoothstep(.073,.137,r.x+.41*r.y-.29*r.z);
            float rack=gauss((r.x+.41*r.y-.29*r.z-.063)/.147);
            float flag=gauss((r.y+.093*r.z-.21+.41*r.x)/.286);
            float kicker=gauss((r.y+.3*r.z+.29*r.x+.14)/.119);
            float black=gauss((r.z+.32*r.y-.037)/.416);
            float pen=gauss((r.z+.33*r.x-.031)/.074);
            float brass=smoothstep(.29,.383,r.z+.131*r.y);
            float gleam0=gauss((r.y+.723*r.z-.41*r.x-.23-.114*hot)/.083);
            float split=gauss((r.z+.647*r.x-.141*r.y-.37+.021*hot)/.027);
            float flare=gauss((r.x+.47*r.z-.84)/.031);
            float glint=gauss((r.x+.316*r.z+.147*r.y-.339)/.021);
            float blob=smoothstep(-.3,.23,r.x+.376*r.y-.431*r.z+.087*damp);
            float shadow=gauss((a.y+1.314+.231*a.x)/.217);
            float bubble=gauss((bias0-.176)/.067)*smoothstep(-.167,.19,dry+.41*scratch);
            float enamel=.897+.14*wet+.054*crumple+.037*scratch+.227*hot+.058*chip;
            vec3 mica=mix(vec3(.167,.019,.002),vec3(.841,.231,.014),sat(.417+.41*wet+.317*dry+.531*hot+.184*crumple));
            mica=mix(mica,vec3(.473,.114,.009),.317*shadow);
            mica*=enamel*(1.+.451*bias0+.137*bubble);
            vec3 sheen=mix(vec3(1.11,.813,.486),vec3(1.13,1.089,.979),sat(.371+.781*graze));
            fill=mica*(.101+.173*sat(dot(bn,vec3(.63,-.244,.741)))+.143*graze+.271*blob);
            fill+=mica*room*(.59+.214*damp);
            fill+=room*sheen*(.217+.719*graze+.127*hot+.077*bubble);
            fill+=sheen*(.11*gleam0+.094*split+.206*flare+.043*glint)*(.89+.113*damp+.197*crumple);
            sun=mica*day*(.127+.957*sat(dot(bn,light)))+sheen*2.47*pow(sat(dot(r,light)),77.);
            float side0=gauss((r.x-.63*r.y+.174)/.34);
            float sun0=smoothstep(-.16,-.02,r.y+.19*r.x-.57*r.z);
            fill*=.417+.317*dark+.211*brass+.137*hot+.074*crumple;
            fill+=mica*(.013+.363*flag+.129*sun0+.17*brass);
            fill+=vec3(1.01,.763,.427)*(.074*kicker+.163*rack)*(.14+.91*side0);
            fill+=polar*((.84+.17*damp)*kicker*pen+.33*flag*rack*black)*(.31+.69*brass);
            fill+=day*(.169*pow(sat(dot(r,normalize(vec3(-.31,.471,.69)))),16.));
            float back=smoothstep(4213.,4251.,frame);
            float release=1.-smoothstep(4286.,4312.,frame);
            // A grazing reflection travels along the seam below the cloth.
            float x=a.x+4.094;
            float line=a.y+3.069-.276*x-.091*x*x-.049*sin(3.48*x)-.021*sin(8.71*x);
            float dep=gauss((line-.089)/.123)*gauss((x-.337)/1.629);
            float ridge0=gauss((line+.011)/.043)*gauss((x-.247)/1.431);
            float twin=gauss((line+.127)/.023)*gauss((x+.197)/1.106);
            float tr=smoothstep(4242.,4296.,frame);
            float glide=gauss((x-1.621*tr)/(.026+.089*tr));
            float dotted=1.+.334*damp+.249*crumple+.137*chip+.41*hot;
            float mark=(.117*ridge0+.111*twin+.091*dep)*(.381+.521*blob+1.237*gleam0);
            fill+=vec3(.997,.413,.071)*mark*dotted;
            fill+=back*release*day*dotted*(ridge0+.479*twin+.37*dep)*(.143+glide*(.841+1.717*(1.-tr)));
            vec3 pocket=sealedEdge(a,r);
            fill=fill*(1.-.61*pocket.y)+day*pocket.x*(.33+.418*flag+.447*dark)+polar*pocket.z*(.54+.47*kicker);
            float stain=lace(a*vec2(16.71,46.1));
            float trace0=a.y+2.37-.214*(a.x+2.71)+.041*sin(5.14*a.x)+.00134*chip;
            float line0=gauss(trace0/.00213)*gauss((a.x+2.17)/.716);
            float silver=gauss((trace0+.0059)/.0031)*gauss((a.x+2.214)/.513);
            float shine=sat(.661+.447*chip+.787*stain-.137*damp);
            fill*=1.-.461*line0*shine;
            fill+=vec3(1.236,.813,.521)*silver*shine*.17;
            float lane=abs(a.x-4.77);
            float bleed=gauss((lane-.207)/.274);
            fill*=1.-.416*bleed;
            sun*=1.-.714*bleed;
        }else if(mat==9){
            vec2 m0=vec2((uv.y-8.)/.0201+255.,uv.x/.103);
            float small=lace(m0*.293)+.376*lace(m0*1.731);
            float tooth=lace(m0*vec2(1.71,3.41))+.417*lace(m0*6.14);
            float fold=hot+.411*bias0-.197*wet+.068*small;
            float ruck=.0043*fold+.00121*dry+.000761*small+.000314*tooth;
            vec3 bn=relief(P,ruck,n,.91);
            vec3 r=reflect(-v,bn);
            vec3 alloy=mix(vec3(.847,.329,.056),vec3(1.012,.727,.197),sat(.517+.481*wet+.671*hot+.141*small));
            alloy*=.881+.207*bias0+.171*small+.196*tooth+.178*dry;
            float bounce=sat(dot(bn,light));
            vec3 env=reflected(r,.113,frame)+vec3(1.17,.793,.603)*gauss((r.y-.374*r.z+.143)/.119);
            env+=vec3(.367,.458,.619)*gauss((r.y-.637-.18*r.x)/.38);
            fill=alloy*env*(.621+.64*graze)+alloy*vec3(.163,.146,.124);
            sun=alloy*day*(.44*bounce+.084)+vec3(2.,1.467,.671)*pow(sat(dot(r,light)),57.);
        }else{
            fill=vec3(.31,.144,.073);
            sun=fill*day*facing;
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
            float altitude=smoothstep(376.,404.,m.y);
            float take=altitude*gauss((frame-4447.)/9.3)+(1.-altitude)*gauss((frame-4482.)/8.67);
            float sweep=altitude*(944.+(frame-4438.)*6.2)+(1.-altitude)*(1043.-(frame-4475.)*4.87);
            float spot=gauss((uv.x-sweep)/23.);
            float bow=gauss((uv.y-.933)/.077);
            fill*=.641+.117*sheen;
            fill+=vec3(1.363,1.159,.839)*take*(.41*bow+leading+.117*band)*(.11+2.91*spot);
            fill+=day*.67*take*spot*(.17+.83*gauss((uv.y-.217)/.091));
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
        if(frame>4435.5&&frame<4512.5){
            vec2 wear=uv*vec2(3.171,13.19);
            float bite=comb(37.77*uv.y+.17*seed+.051*band);
            float w=gauss((ray.y+.391*ray.z-.41*ray.x+.071)/.047);
            float fire=gauss((ray.x-.491*ray.y+.314)/.144);
            float heat=gauss((ray.y+.387*ray.x+.331*ray.z+.041)/.314);
            float dark=smoothstep(.091,.363,ray.z-.161*ray.y);
            float glow=sat(dot(n,normalize(vec3(-.31,.131,.47))));
            fill*=.241+.533*dark+.217*glow+.171*heat+.051*bite+.117*seed;
            fill+=metal*vec3(.493,.384,.239)*fire*heat*(.391+.711*glow);
            fill+=vec3(1.041,1.07,1.17)*w*(.071+.317*metal)*(.741+.47*pit+.141*bite);
            float hit=gauss((frame-4447.)/5.31)*gauss((m.y-428.)/4.07)+gauss((frame-4482.)/4.83)*gauss((m.y-344.)/4.712);
            fill+=metal*day*hit*fire*1.37;
            sun*=.691;
        }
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
        float top=sat(dot(n,normalize(vec3(-.513,.517,.651))));
        float steep=pow(sat(dot(n,normalize(vec3(-.713,.414,.593)))),8.);
        fill=fill*(.443+.717*top+.17*twist)+steep*vec3(.479,.413,.287);
        if(uv.x>18.95&&dist<16.){
            fill=vec3(.807,.467,.219)*(.284+.161*graze+.391*top);
            sun*=.741;
        }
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
        float g1=sat(dot(n,normalize(vec3(-.59,.317,.841))));
        float rim0=gauss((ray.y+.43*ray.x-.297)/.124);
        float dash=gauss((ray.y+.43*ray.x-.357)/.031);
        float streak=gauss((ray.z+.37*ray.x-.571)/.274);
        fill*=.21+.54*g1;
        fill+=vec3(.783,.847,1.04)*(.671*rim0+.891*dash)*(.16+.84*streak);
        fill+=day*(.046+.16*graze)*g1;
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
        fill=vec3(.014,.021,.032)+sky*(.091+.317*graze);
        sun=polar*pow(gleam,123.);
    }else if(mat==14){
        float sunward=sat(dot(-v,light));
        vec3 room=vec3(.051,.059,.063)+vec3(.171,.149,.133)*gauss((v.y-.03)/.713);
        float side=gauss((v.x+.731*v.y-.04)/.53);
        float haze=smoothstep(-.57,.29,v.y);
        float beam=gauss((v.x+.371*v.y-.67)/.291);
        fill=room*(.371+.397*side+.397*haze)+.016*reflected(-v,.413,frame);
        fill+=vec3(.643,.557,.493)*(.163*beam+.047*side)+.471*pow(sunward,22.);
    }
    if(mat!=14){
        sun*=1.-.979*sh;
        fill*=1.-.227*sh;
    }
    if(skirt>.5 && (mat==1 || mat==6 || mat==5 || mat==7 || mat==4 || mat==8)){
        // The back of the cable is in the shade of the deck. The return
        // curve sees a smaller piece of the sky. Occlusion close to the
        // crossing, particularly beneath the small fillet of adhesive.
        vec3 p0=32.*P;
        float altitude0=p0.y-.228*p0.x;
        float close0=1.-smoothstep(8.,22.,abs(p0.x));
        float blind=1.-smoothstep(-2.41,2.137,altitude0);
        float rim0=gauss((altitude0+2.97)/.337);
        float varnish=(mat==6||mat==1)?1.:.0;
        float blot=gauss((p0.x-4.914-.216*altitude0)/1.141)*gauss((altitude0+1.331)/1.526);
        float collar=gauss((abs(p0.x)-9.17)/1.613);
        float arch=gauss((p0.z-2.67)/1.74);
        float recess=gauss((altitude0+2.37)/.771)*arch;
        float shade0=(1.-.431*blind*close0)*(1.-.73*blot*varnish);
        shade0*=1.-.51*collar*(1.-varnish);
        shade0*=1.-.273*recess;
        fill*=shade0;
        sun*=shade0;
        fill+=vec3(.067,.031,.018)*rim0*close0*varnish;
    }
    if(frame<4355.){
        float sheen=.071*gauss((ray.z-.447-.317*ray.x-.47*ray.y)/.103);
        float glow=smoothstep(4208.,4283.,frame);
        float a0=.0001+.867*reveal*reveal*reveal+.133*glow;
        fill*=a0;
        sun*=a0;
        fill+=bond*sheen*glow*(1.-glow);
        if(mat==6&&frame<4262.)fill+=glints(P,frame)*mix(vec3(.671,.851,1.32),vec3(1.146,.926,.664),smoothstep(4176.,4219.,frame));
    }

