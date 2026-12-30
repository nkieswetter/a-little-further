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

const vec3 upG=vec3(0.,1.,0.);
const vec3 noon=vec3(1.234,1.004,.743);
const vec3 cool=vec3(.648,.831,1.141);
const vec3 rust=vec3(.432,.071,.021);
float bar(float u){return abs(fract(u+.5)-.5);}
float fine(float f){return 1.-smoothstep(.17,.72,fwidth(f));}
vec3 dome(vec3 r) {
    // A low, cool, broken line of December cloud over the water.
    float h=asin(clamp(dot(r,upG),-.97,.999));
    float yaw=atan(r.x,-r.z+1.e-9);
    vec2 a=vec2(yaw,h);
    vec3 blue=mix(vec3(.742,.733,.689),vec3(.085,.247,.514),1.-exp(-4.171*max(.0,h)));
    float band=gauss((h-.057)/.071);
    vec2 q=vec2(yaw*4.17,h*12.14);
    float upper=lace(q*.679+vec2(-.378,.271));
    float scud=lace(q*vec2(1.241,1.337)+.81*upper+.22*lace(q*3.72));
    float eddy=lace(q*vec2(3.661,5.541)+.67*scud);
    float spray=lace(q*vec2(9.218,19.61)+.841*eddy);
    float v=.921*upper+.626*scud+.248*eddy+.087*spray;
    float keel=smoothstep(.079,.128,h-.014*scud);
    float white=smoothstep(.034,.341,v-.371*smoothstep(.183,.396,h));
    vec3 cloud=mix(vec3(.376,.417,.469),vec3(1.,.951,.831),
        smoothstep(-.16,.68,.727*v+.317*scud+.21*eddy+.076*spray+h-.082));
    float powder=smoothstep(.094,.759,lace(a*vec2(8.31,83.2)+.84*scud)+.476*lace(a*vec2(5.714,42.731)));
    vec3 sky=mix(blue,cloud,white*keel*.876);
    sky+=vec3(.105,.062,.012)*band;
    sky=mix(sky,vec3(.87,.883,.889),.331*powder*(.13+.763*smoothstep(.01,.181,h)));
    float sunw=sat(dot(r,light));
    sky=mix(vec3(.673,.73,.781),sky,smoothstep(-.013,.063,h));
    sky=mix(vec3(.437,.547,.673),sky,smoothstep(-.022,.017,h));
    vec2 cell=r.xz/max(.271,r.y);
    vec2 f0=mat2(.82,.57,-.57,.82)*cell;
    float sc=lace(f0*vec2(1.061,2.87));
    float tail=lace(f0*vec2(1.928,6.54)+1.02*sc);
    float soft0=lace(f0*vec2(8.53,16.71)+.67*sc+.287*tail);
    float drift=smoothstep(-.34,.62,.971*sc+.488*tail+.343*soft0+.117*lace(f0*29.74));
    vec3 overhead=mix(vec3(.091,.203,.381),vec3(.763,.784,.811),drift*.854);
    sky=mix(sky,overhead,smoothstep(.22,.511,h));
    return sky+noon*(.37*pow(sunw,9.)+1.178*pow(sunw,77.)+2.35*pow(sunw,722.));
}
vec3 shedWood(vec2 w,float faded){
    float wash=lace(w*vec2(1.85,6.3));
    float knot=lace(w*vec2(4.106,28.3)+wash*.73);
    float fiber=lace(w*vec2(17.2,261.2)+wash*1.13+.804*knot);
    float stria=comb(w.y*82.21+wash*.81+knot*.57);
    float wear=smoothstep(.019,.573,knot+fiber*.37);
    vec3 c=mix(vec3(.211,.062,.014),vec3(.719,.389,.122),sat(.437+.293*wash+.271*knot+.197*fiber));
    c=mix(c,vec3(.352,.282,.206)*(.76+.441*knot),faded);
    return c*(.93+.393*fiber+.147*stria-.214*wear);
}
float railSun(vec2 a){
    float blade=smoothstep(-18.16,-18.,a.y)*(1.-smoothstep(.784,1.003,a.y));
    float toe=1.-smoothstep(.023,.112,abs(a.x));
    float wood=smoothstep(-.311,-.278,a.x)*(1.-smoothstep(-.109,-.059,a.x));
    float sleepZ=bar((a.y-.316)/1.508)*1.508;
    float beam=gauss((sleepZ-.089)/.053)*(1.-smoothstep(.38,.532,abs(a.x)));
    return sat((.59*toe+.923*wood+beam*.726)*blade);
}
vec3 ashTree(vec2 t,vec3 p,vec3 n,vec3 v,float windowX,out vec3 bent){
    float young=step(22.,t.x);
    float s=t.x-20.-5.*young;
    vec2 w=vec2(s,t.y);
    vec2 centre=vec2(.117,.0551);
    vec2 at=(w-centre)/vec2(.044,.009);
    float r=length(at);
    float run=lace(w*vec2(4.28,25.7));
    float bentline=w.y+.0037*run+.0019*sin(13.6*s+1.2*w.y)+.0014*sin(97.*w.y+6.41*s);
    bentline+=.0097*exp(-.357*r*r)*(at.y+.09);
    float grain0=lace(vec2(13.15*s,bentline*119.3)+run*.65);
    float bark=lace(vec2(31.7*s,bentline*526.9)+.44*grain0);
    float fibre=lace(vec2(76.1*s,bentline*1761.)+.79*grain0+.67*bark);
    float latewood=smoothstep(.18,.963,comb(bentline*164.4+.934*run+.371*grain0));
    float ray=comb(bentline*533.+run*.917+grain0*.533);
    float pith=exp(-.94*r*r)*(1.+.553*comb(1.482*r+.47*grain0));
    float singe=smoothstep(.16,.457,lace(vec2(s*11.2,w.y*274.)+.89*grain0)-.33*abs(s));
    float oil=1.-smoothstep(.0,.073,length((w-vec2(.219,.052))*vec2(1.,1.37)));
    float edge0=1.-smoothstep(.006,.024,w.y+.003*grain0);
    vec3 core=mix(vec3(.729,.306,.078),vec3(.261,.059,.012),sat(.243-.316*grain0+.27*run+.294*latewood+.369*singe));
    core*=1.+.213*bark+.248*fibre+.079*ray-.676*pith-.492*oil;
    core=mix(core,vec3(.181,.094,.027)*(.978+.463*grain0+.356*fibre),edge0*.67);
    float abrasion=gauss((w.y-.071-.0011*run-.027*s)/.00057)*gauss((s-.130)/.097);
    core+=vec3(.277,.202,.073)*abrasion;
    float scuff=gauss((s-.002)/.073)*smoothstep(.079,.478,grain0+.317*bark+.127*fibre);
    core=mix(core,vec3(.854,.541,.208)*(.817+.374*bark),scuff*.68);
    float h=.000062*fibre+.000215*bark+.00037*grain0-.000191*latewood+.000044*ray-.00019*abrasion;
    float cut=gauss((w.y-.029+.063*s+.00021*bark)/.00034)*gauss((s-.109)/.078);
    float shallow=gauss((w.y-.027-.00031*grain0+.051*s)/.00023)*gauss((s-.102)/.048);
    float screw=gauss((length(w-vec2(.219,.052))-.0214)/.0025);
    float ends=gauss((abs(s)-.016)/.047)*smoothstep(.23,.397,grain0+.511*bark);
    core*=1.-.539*screw-.343*cut-.074*ends;
    core+=noon*(.147*shallow+.084*cut+.119*ends);
    float bruised=1.-smoothstep(.003,.028,w.y+.0021*grain0);
    core*=1.-.49*bruised;
    // Grain on a new blank, shaved just inside the pencil line.
    float q=w.y-.029*s+.00231*lace(w*vec2(1.7,9.7))+.0022*cos(15.1*s+.22*grain0);
    float blade=lace(vec2(12.44*s,q*217.));
    float nap=lace(vec2(79.5*s,1106.*q)+blade*.37);
    float spruce=comb(112.3*q+.273*blade+.679*run);
    float shaving=gauss((q-.047)/.0011)*smoothstep(.07,.407,blade)*gauss((s+.164)/.138);
    float tide=comb(q*284.+.447*blade+.273*nap+.114*spruce);
    vec3 milk=mix(vec3(.563,.282,.083),vec3(.967,.737,.404),sat(.68+.43*blade+.24*run+.201*spruce+.173*nap));
    float straws=lace(vec2(28.71*s,579.*q)+.71*blade);
    float brush=lace(vec2(67.51*s,1833.*q)+.361*straws+.117*run);
    float curl=comb(q*83.+.17*blade+.32*run+.26*sin(22.*s-53.*q));
    float pits=smoothstep(.317,.613,brush+.416*straws+.526*blade-.17*curl);
    float fleck0=gauss((q-.052+.00056*straws+.013*s)/.00047)*gauss((s+.113)/.071);
    float rule=gauss((s+.141-.191*w.y+.00012*nap)/.00076)*gauss((w.y-.066)/.036);
    milk*=.967+.082*tide+.091*nap+.131*blade-.19*shaving+.223*straws+.095*curl+.172*brush;
    milk=mix(milk,vec3(.426,.179,.042),pits*.636);
    milk*=1.-.574*fleck0-.243*rule;
    milk+=vec3(.421,.31,.173)*gauss((q-.053+.013*s)/.00061)*gauss((s+.119)/.058);
    milk*=1.-.481*gauss((length(w-vec2(-.197,.0465))-.0161)/.0038);
    milk*=1.-.358*bruised;
    float seam=(abs(windowX)<7.)?4.:s-.878*(w.y-.047)+.00396;
    float bite=step(7.,abs(windowX))*gauss((seam+.00024*nap)/.00166);
    float inkLine=gauss((seam+.0031+.00046*nap)/.00038);
    float plane=gauss((seam+.0023)/.0014)*(.821+.36*nap);
    float flush=gauss((length(w-vec2(.0007,.071))-.0059)/.00177)
               +gauss((length(w-vec2(-.0425,.0231))-.0059)/.00161);
    flush*=step(7.,abs(windowX));
    core=mix(core,milk,young)*(1.-.74*bite-.281*inkLine-.429*flush)+plane*vec3(.381,.237,.122);
    h=mix(h,.000131*blade+.000087*nap-.00009*tide+.000051*spruce+.00016*straws+.000067*brush-.000116*pits-.000087*rule,young)-.00046*bite-.00024*flush;
    bent=relief(p,h,n,.801);
    return core;
}
float blocksun(vec3 o,vec3 s,vec3 extent0){
    vec3 l=(-extent0-o)/s;
    vec3 h=( extent0-o)/s;
    vec3 k=min(l,h),j=max(l,h);
    float near0=max(.0,max(k.x,max(k.y,k.z)));
    float far0=min(j.x,min(j.y,j.z));
    return smoothstep(-.046,.072,far0-near0);
}
vec3 campAxes(vec3 v,float theta){
    vec3 x0=vec3(cos(theta),-upG.z*sin(theta),upG.y*sin(theta));
    return vec3(dot(v,x0),dot(v,upG),dot(v,cross(x0,upG)));
}
float campSun(vec3 p,vec2 origin,float theta,float width,float depth0,float height0,bool opened){
    vec3 centre=vec3(origin.x,.109,origin.y);
    vec3 o=campAxes(p-centre,theta);
    vec3 beam=campAxes(light,theta);
    float a=blocksun(o-vec3(0.,height0-.21,0.),beam,vec3(width+.217,.183,depth0+.212));
    a=max(a,blocksun(o-vec3(0.,height0*.42,-depth0+.062),beam,vec3(width,height0*.55,.17)));
    for(int j=-1;j<=1;j+=2){
        a=max(a,blocksun(o-vec3(float(j)*width,height0*.471,.0),beam,vec3(.089,height0*.55,depth0)));
    }
    if(opened){
        a=max(a,blocksun(o-vec3(.0,height0-.233,depth0+1.32),beam,vec3(width-.242,.189,1.284)));
    }else{
        a=max(a,blocksun(o-vec3(.0,height0*.4,depth0),beam,vec3(width,height0*.58,.061)));
    }
    float bed=length(max(vec2(0.),abs(o.xz)-vec2(width,depth0)));
    return sat(max(a,gauss(bed/.59)*.86));
}
float hutShade(vec3 p){
    if(abs(p.x-63.)>37.||abs(p.z+118.)>29.)return 0.;
    return max(campSun(p,vec2(58.,-121.),.301,6.7056,2.4384,2.83,true),
               campSun(p,vec2(73.416,-113.154),.448,3.087,1.98,2.391,false));
}
void shore(vec3 n0,vec3 v,vec3 p,float dist0,vec2 press,out vec3 a,out vec3 b){
    vec2 k=p.xz;
    float x=k.x,z=k.y;
    float sea=sat(-press.y*.5);
    float drag=sat(press.x);
    float heap=sat(press.y);
    float work=sat(drag+.631*heap);
    vec2 land=mat2(.853,-.522,.522,.853)*k;
    float bank=lace(land*vec2(.122,.076));
    float scooped=lace(land*vec2(.238,.641)+.413*bank);
    float dry=lace(land*vec2(1.9,.95));
    float swell=lace(land*vec2(4.2,6.14)+.813*dry);
    float rift=lace(land*vec2(9.12,13.44)+1.37*swell);
    float grit=lace(k*65.53+.67*rift);
    float fleck=lace(k*237.12+.841*grit);
    float quartz=lace(k*983.14);
    float ash=lace(k*22.146);
    float salt=lace(k*101.4+.381*ash);
    float crosswind=land.y;
    float shear=land.x;
    float lee=smoothstep(-.311,.217,bank-.476*scooped+.237*dry+.038);
    float bed=gauss((x-.229-.059*z)/2.01)*smoothstep(-21.3,-15.11,z);
    float ribs=5.31*crosswind+.859*sin(2.453*crosswind+.48*shear)
        +.78*(.386*sin(1.58*shear+.957*crosswind)+.136*sin(4.1*shear-1.81*crosswind))
        +.116*sin(1.92*x+3.21*z);
    float crest=comb(ribs)-.343*comb(2.*ribs-.25)+.12*comb(3.*ribs-.25);
    float curl=1.28*sin(.928*land.y+.634*land.x)+.861*sin(.284*land.x-1.83*land.y);
    float shift=5.46*land.y+curl+.767*dry+.268*swell+.106*rift;
    float wind=comb(shift)-.224*comb(2.*shift+.271);
    float duneWind=lace(land*vec2(.214,.29)+.41*bank-.57*scooped);
    float fan=smoothstep(-.161,.397,.639*bank+.83*duneWind-.317*dry+.13*scooped);
    float streak=smoothstep(-.362,.398,.22+lace(land*vec2(.586,.124)));
    float wake=smoothstep(39.711,47.93,-z);
    float weather=(.131+lee*.61)*(.113+.868*fan+.27*streak)*(1.-.594*bed)*(1.-.819*work);
    weather+=wake*(.451+.21*dry+.311*scooped+.257*bank)*smoothstep(.0,4.,-x);
    // A weathered tongue of quieter sand just past the second pennant.
    weather*=1.-.437*gauss((z+23.067-.239*(x+5.86))/1.646);

    float small=mix(crest,wind,smoothstep(7.,19.,abs(z+12.)))*weather;
    float strand=comb(3.12*crosswind+.27*shear+.76*scooped+.217*dry-.271*rift);
    float tail=gauss((x-15.6+1.482*sin(.237*z)+.19*z+.447*cos(.448*z)-.341)/2.83);
    float strip=smoothstep(-.227,.237,dry+.476*bank+.473*scooped);
    float curls=small+.271*strand*weather*strip;
    float scorch=gauss((land.x+3.1+.417*land.y+.468*scooped)/.413);
    float pock=smoothstep(.227,.73,grit+.38*fleck);
    float f=.0191*bank+.0097*scooped+.0033*swell+.00211*rift+.0038*curls+.00108*grit+.00047*fleck+.000223*quartz-.00131*pock;
    float till=gauss((drag-.71)/.213);
    vec3 n1=relief(p,f*(1.-.614*work)+.0013*ash-.00077*till,n0,.871);
    vec3 drybase=mix(vec3(.377,.231,.127),vec3(.894,.683,.426),sat(.549+.441*bank+.348*dry+.237*scooped+.117*rift+.087*strand));
    vec3 shade=mix(vec3(.379,.218,.113),vec3(.921,.73,.481),sat(.521+.271*swell+.26*dry+.279*rift+.097*curls));
    vec3 earth=mix(drybase,shade,.513);
    vec3 core=mix(vec3(.178,.084,.033),vec3(.609,.387,.207),sat(.393+.796*grit+.213*dry+.357*rift));
    vec3 base=mix(earth,core,sat(1.14*drag-.057*ash));
    float grain0=1.+.071*swell+.093*rift+.147*grit+.183*fleck+.249*quartz-.217*pock+.127*salt;
    float yellow=.063*bank+.053*dry+.048*curls+.034*strand*strip*weather;
    float litter=smoothstep(.164,.62,ash+.241*grit+.237*scooped);
    float ridge=smoothstep(.217,.64,bank+.273*scooped+.171*dry+.231*rift);
    float bank0=smoothstep(9.71,26.11,abs(x))+smoothstep(43.,78.,-z);
    float rustle=sat((.615*bank0*ridge+.332*tail+.173*scorch)*litter);
    base=mix(base,vec3(.166,.116,.049),rustle);
    base*=grain0*(.946+.833*yellow+.124*heap-.121*drag+.049*till);
    float slip=comb(1.67*land.y+.389*shear+.783*scooped+.294*swell)*tail;
    base*=1.+.096*slip-.053*scorch*litter;
    // Darker slip faces and pale, mobile sand follow the actual
    // surface. Dampen the high-frequency deposit on the long view.
    float sills=smoothstep(.079,.268,length(n0.xz));
    float leeFace=smoothstep(-.16,.38,n0.x+.789*n0.z);
    vec3 hard=vec3(.263,.144,.082);
    vec3 fineSand=vec3(.896,.698,.442);
    float scrub=bank0*sat(.66*ridge+.66*rustle+.367*tail);
    float outcrop=sat(.071+.436*scrub+.523*sills*(1.-leeFace));
    float heightShadow=gauss((x-22.-.021*z)/4.2)*gauss((z+36.)/14.7);
    float coarse=lace(land*vec2(.61,1.314)+.633*bank+.187*rift);
    float dust=gauss((n0.x-.14)/.367)*(.114+.138*coarse+.34*leeFace*sills);
    base=mix(base,mix(fineSand,hard,outcrop),.253*smoothstep(14.,51.,dist0));
    base*=1.-.17*outcrop+.17*dust+.167*heightShadow*leeFace-.118*(1.-leeFace)*sills;
    float occl=railSun(k);
    float watch=gauss((x+2.22-3.444*(z+19.74))/.059)*smoothstep(-20.055,-20.01,z)*(1.-smoothstep(-19.8,-19.74,z));
    float house=hutShade(p);
    float block=max(occl,max(house,watch));
    a=base*cool*(.147+.222*sat(n1.y))*(1.-.414*drag-.33*block);
    b=base*noon*(.039+.987*sat(dot(n1,light)));
    float glint=smoothstep(.331,.631,quartz+.331*fleck);
    b+=noon*.233*glint*pow(sat(dot(reflect(-v,n1),light)),27.);
    b*=1.-.929*block;
    if(sea>.001){
        float surge=.685*x-.728*z+6.7*sin(z*.037);
        float seafoam=lace(land*vec2(.733,.062))+.712*lace(land*vec2(.097,.583));
        float breakers=comb(surge*.327+.194*seafoam);
        float ranks=smoothstep(.19,.633,seafoam+.293*breakers);
        float shoal=gauss((surge-225.)/13.57);
        float rows=comb(.078*surge+.41*seafoam);
        vec3 cold=mix(vec3(.014,.058,.113),vec3(.113,.221,.322),sat(.39+.637*seafoam+.117*rows));
        vec3 foam=vec3(.61,.671,.683)*(.046+.587*shoal)*ranks;
        a=mix(a,cold+foam,sea);
        b*=1.-sea;
    }
}
// @fabric
    float lam=.918,tau=.747,ib=.68,self=.074,curl=.113*(1.-nv),hair=.018;
// @base
    vec3 fill=vec3(.0),sun=vec3(.0);
    vec3 m=P*12.+vec3(-2.753,.161,-27.38);
    float r=12.*length(eye-P);
    float facing=sat(dot(n,light));
    float edge=pow(1.-sat(nv),3.);
    float occlusion=mat==14||windowX<.0?.0:maskShadow(mat==0?.0000097:.0000061+.000009*(1.-facing));
    float glaze=sat(dot(reflect(-v,n),light));
    if(mat==1){
// @finish
        vec2 rest=vec2(uv.y*.1,uv.x*.09906);
        float colour=lace(rest*vec2(3.125,4.317));
        float aspect=lace(rest*vec2(6.22,29.164));
        float snag=lace(rest*vec2(38.7,43.31));
        float seam=sat(pigment.g);
        float hem=sat(pigment.r);
        float tan0=pigment.b;
        float web=comb(819.*rest.x+.103*snag)+comb(701.*rest.y+.192*snag);
        float ruche=comb(18.26*rest.y+.107*aspect-.318*rest.x);
        vec3 ivory=mix(vec3(.879,.784,.567),vec3(.596,.459,.284),.157+.127*colour+.638*tan0);
        float thread=.962+.056*colour+.043*aspect+.043*snag+.093*web+.031*ruche;
        float spar=gauss((rest.y+.893)/.035)+gauss((rest.y-.363)/.039);
        float rib=gauss(bar((rest.x+5.992)/.2926905)/.05);
        float te=smoothstep(.901,.987,abs(rest.y));
        float show=1.;
        float shadowline=(.243*rib+.287*spar+.093*te);
        float flax=lace(rest*vec2(116.8,72.14));
        float dope=lace(rest*vec2(294.4,171.07));
        float bias0=comb(174.36*rest.x+.14*flax)+comb(141.34*rest.y+.13*dope);
        float oil=smoothstep(.31,.571,colour*.461+.871*flax+.157*snag);
        float fold=cos(238.*rest.x-.86*flax+7.2*rest.y)*gauss((rest.y+.872)/.098);
        vec3 color0=ivory*thread*(1.-shadowline);
        color0*=.999+.096*flax+.093*dope+.061*bias0-.13*oil+.047*fold;
        color0=mix(color0,color0*vec3(.78,.60,.412),.269*oil);
        float hand=gauss((rest.y+.962)/.034)*smoothstep(.23,.77,aspect+.372*flax);
        color0*=1.-.317*hand;
        color0*=1.-.693*ink*show;
        color0+=vec3(.173,.129,.073)*seam+.14*hem;
        float press=.000161*flax+.000041*dope+.000321*fold+.00116*aspect+.000281*snag+.00173*seam-.00119*ink+.00069*hem+.00042*web;
        vec3 tilt=relief(m,press,n,.591);
        float under=smoothstep(-.43,.29,dot(tilt,light));
        float transmitted=sat(dot(-tilt,light));
        vec3 glow=mix(vec3(.741,.438,.231),vec3(.993,.893,.617),under);
        fill=color0*cool*(.317+.144*sat(tilt.y))+.132*glow*edge;
        sun=color0*noon*(.069+.813*sat(dot(tilt,light)))+.114*noon*edge;
        fill+=transmitted*glow*(.347+.21*aspect)*(1.-shadowline-.141*seam);
        if(rest.x<-5.92&&r<3.9){
            // Compressions at two plies sinking into the muslin.
            float dx=(rest.x+5.992)*1000.;
            float s0=.5+uv.x*.05;
            float pass0=floor((s0-.0381)/.0291+.5);
            float z0=(s0-.0381-.0291*pass0-.00319*sin(.733*pass0))*1600.;
            float s1=gauss((dx-42.4)/1.43)*gauss(z0/1.417);
            float s2=gauss((dx-37.2)/5.81)*gauss((z0+.47)/2.091);
            float arc=(1.-.737*s1-.394*s2-.441*gauss((dx-24.4)/8.17));
            fill*=arc;
            sun*=arc;
        }
    }else if(mat==0){
        shore(n,v,m,r,uv,fill,sun);

    }else if(mat==14){
        fill=dome(-v);
    }else if(mat==2&&uv.x>30.){
        vec2 local=uv-vec2(36.,.0);
        float rr=abs(local.x);
        float river=lace(vec2(8.*local.x,29.*local.y));
        float grain1=lace(local*vec2(9.6,176.)+.731*river);
        float fine1=lace(local*vec2(54.1,734.)+.371*grain1);
        float wave=local.y+.00217*grain1+.0033*sin(15.17*local.x+1.14*river);
        float lamina=wave*68.21+.071*river+.21*local.x;
        float seam=gauss(bar(lamina)/.031)*fine(lamina);
        float tone=comb(lamina*.5+.091*river);
        float season=comb(lamina*2.08+grain1*.411+.078*fine1);
        vec3 ash=mix(vec3(.286,.079,.019),vec3(.811,.436,.143),sat(.537+.274*grain1+.179*river+.102*season+.219*tone));
        float burr=gauss((local.y-.042-.032*rr-.0016*grain1)/.0067);
        float sanded=smoothstep(.073,.252,grain1+.716*fine1+.81*river)*burr;
        float abrasion=gauss((local.y+.032+.017*local.x+.00014*fine1)/.00037)*gauss((rr-.14)/.078);
        ash*=1.02+.159*fine1+.091*grain1-.436*seam-.316*abrasion;
        ash+=vec3(.516,.312,.161)*sanded;
        vec3 br=relief(m,.00017*fine1+.000151*grain1-.00021*seam+.000186*season,n,.628);
        vec3 ray=reflect(-v,br);
        float glint=gauss((ray.y-.363+.192*ray.z)/.171);
        float brass=gauss((ray.x+.387+.093*river)/.081);
        float varnish=.863+.173*river+.138*grain1-.561*sanded;
        ash*=.842+.11*grain1-.167*seam;
        fill=ash*(cool*(.325+.298*sat(br.y))+noon*(.137+.092*sat(-br.y)));
        fill+=cool*varnish*(.118*edge+.113*glint+.113*brass);
        sun=ash*noon*(.117+.873*sat(dot(light,br)))+noon*varnish*(1.817*pow(sat(dot(ray,light)),42.)+.11*edge);
        if(abs(windowX)<7.){fill=vec3(.228,.119,.048);sun=vec3(.416,.166,.041)*facing;}
    }else if((mat==3||mat==4||mat==5||mat==8)&&uv.x< -106.){
        // Burnished faces, small heel of oil and rolled-in scale.
        // Read the rub with the light in local coordinates.
        vec2 steel=uv+vec2(113.,.0);
        vec2 oval=vec2(.81,1.)*steel;
        float darkBody=mat==8?.57:1.;
        float bright=mat==5?1.:.0;
        float turned=length(oval);
        float pit=lace(steel*317.+.311*lace(steel*84.));
        float blue=lace(steel*112.63+.18*pit);
        float scar=comb(turned*1241.+.14*pit+.07*blue);
        float tooth=lace(steel*1421.14+.48*pit);
        float bruise=lace(steel*vec2(141.,2432.)+.476*blue+.71*tooth);
        float mark=gauss((steel.y+.247*steel.x-.0156+.00014*pit)/.00014);
        float spot=smoothstep(.183,.651,blue*.957+.314*pit+.373*tooth);
        float oil=gauss((turned-.0147)/.00126)+.53*gauss((turned-.0221)/.00067);
        float pressure=.000047*tooth+.00011*pit+.00012*blue+.000031*scar+.000009*bruise-.00017*mark-.00027*spot;
        vec3 bn=relief(m,pressure,n,.716);
        vec3 ray=reflect(-v,bn);
        float tone=gauss((ray.y-.574-.371*ray.z)/.214);
        float glint=gauss((ray.x+.309*ray.z+.173)/.061);
        float nick=gauss((ray.y+.49+.143*ray.x+.317*ray.z)/.028);
        float beam=gauss((ray.x-.857*ray.y-.354)/.147);
        float haze=.261+.81*smoothstep(-.284,.691,ray.y);
        vec3 tint=mix(mat==3?vec3(.109,.119,.137):vec3(.043,.051,.067),vec3(.809,.413,.084),bright);
        tint=mix(tint,vec3(.161,.054,.011),.571*spot+.227*oil);
        tint*=.776+.243*blue+.146*tooth+.236*pit+.219*bruise+.072*scar-.261*mark;
        fill=tint*(haze*cool+noon*.217)*darkBody;
        fill+=cool*(.264*tone+.23*beam+.194*nick+.316*glint+.083*edge)*darkBody;
        fill*=.839+.141*blue+.213*pit-.334*oil;
        sun=tint*noon*sat(dot(bn,light))+.741*noon*pow(sat(dot(ray,light)),42.);
        sun+=noon*(.221*tone+.147*glint+.301*nick+.759*mark);
        fill+=noon*oil*(.227*tone+.091*edge+.121*glint);
        fill*=.957-.176*spot-.121*oil;
        if(mat==8){fill*=.273;sun*=.141;}
    }else if(mat==4&&uv.x< -70.){
        float run=uv.x+76.;
        float len=run-.043*uv.y/cycle;
        float flute=lace(vec2(len*473.,uv.y*7.7));
        float yarn=lace(vec2(run*57.,uv.y*4.91));
        float line=comb(uv.y/cycle*5.-run*31.+.172*flute);
        vec3 tilt=relief(m,.000029*flute+.000041*yarn+.000037*line,n,.61);
        vec3 ray=reflect(-v,tilt);
        float horizon=smoothstep(-.22,.59,ray.y);
        float rusted=smoothstep(.17,.57,.781*yarn+.397*flute+.241*lace(vec2(12.7*run,uv.y)));
        vec3 tint=mix(vec3(.064,.081,.109),vec3(.257,.118,.029),rusted);
        vec3 metal=tint*(.827+.321*flute+.151*line+.283*yarn);
        float sky0=gauss((ray.y-.621)/.263);
        float crest=gauss((ray.y+.35*ray.x-.133)/.148);
        float t=abs(windowX);
        float slide=1.59-1.597*smoothstep(2998.,3119.,t);
        float speak=gauss((run-slide)/(.071+.084*slide));
        float ribbon=gauss((run-slide+.183)/.027);
        float sweep=gauss((run+.012*(t-2803.)-.271)/.097);
        float sparkle=(.144+.671*sky0+.381*crest+.136*edge)*(.973+.317*yarn+.382*flute);
        fill=metal*(cool*(.69+.86*horizon)+noon*.09)+cool*(.139*sky0+.08*crest+.073*edge);
        sun=metal*noon*facing+cool*1.16*pow(sat(dot(light,ray)),27.);
        fill+=noon*sparkle*(1.39*speak+.516*ribbon+.957*sweep);
    }else if(mat==12&&uv.x>9.&&m.z < -1.114&&m.z> -2.27&&m.y<.25){
        float grain0=lace(uv*147.73);
        float fleck=lace(uv*853.+.317*grain0);
        float sand=lace(uv*1433.)+.421*lace(uv*1973.);
        float shale=smoothstep(.217,.472,grain0+.363*fleck);
        float texture0=.00083*grain0+.00039*fleck+.00022*sand;
        vec3 side=relief(m,texture0,n,.964);
        float foot=smoothstep(-.006,.043,m.y);
        vec3 bed=mix(vec3(.259,.126,.044),vec3(.941,.743,.44),sat(.47+.318*grain0+.31*fleck+.191*sand));
        bed*=.912+.229*fleck+.381*sand-.473*shale;
        vec3 dust=mix(vec3(.216,.111,.047),bed,.641+.358*foot);
        fill=dust*cool*(.211+.207*sat(side.y)+.131*sat(-side.x))*(.613+.368*foot);
        sun=dust*noon*(.071+.927*sat(dot(side,light)))+.37*pow(sat(dot(reflect(-v,side),light)),31.);
    }else if((mat==3||mat==4||mat==8||mat==5)&&uv.x< -19.){
        bool link0=uv.x> -25.;
        bool pin0=uv.x< -25.&&uv.x> -27.;
        bool spindle=uv.x< -29.&&uv.x> -39.;
        vec2 atlas=uv;
        float bruise=lace(atlas*vec2(197.,157.));
        float nick=lace(atlas*vec2(263.,1364.)+.817*bruise);
        float oil=lace(atlas*vec2(619.,216.)+.83*nick);
        float dry=smoothstep(.173,.592,bruise+.37*nick);
        float h=.000026*nick+.000078*oil+.000067*bruise;
        vec3 normal=relief(m,h,n,.871);
        vec3 ray=reflect(-v,normal);
        float meniscus=gauss((abs(ray.y)-.62+.083*oil+.146*ray.z)/.084);
        float sky0=smoothstep(-.21,.33,ray.y);
        float rim=pow(1.-sat(dot(normal,v)),3.);
        vec3 hearth=mix(vec3(.021,.022,.025),vec3(.19,.104,.046),dry);
        vec3 reflected=mix(vec3(.227,.117,.063),vec3(.316,.473,.761),sky0);
        float tarnish=.817-.274*bruise+.227*nick;
        float gleam=gauss((ray.x-.264*.73*ray.z+.321+.047*oil)/.19);
        vec3 glow=hearth+reflected*(.063+.133*sky0+.139*rim+.049*gleam);
        if(pin0||spindle)glow+=reflected*(.29+.091*oil+.463*gleam);
        if(!link0&&!spindle)glow+=noon*(.041+.479*meniscus+.146*edge);
        if(mat==5)glow=vec3(.51,.228,.063)*(.67+sky0);
        if(uv.x< -39.&&uv.x> -51.){
            glow*=.441+.522*gauss(bar((uv.x+48.)/.01905)/.291);
        }
        fill=glow*tarnish+cool*(.118*meniscus+.043*sky0+.087*edge);
        sun=noon*(glow*.727*facing+3.18*pow(sat(dot(ray,light)),46.)+.49*meniscus+.272*rim);
        float pitch0=length(vec2(uv.x+56.,uv.y));
        if(uv.x< -51.){
            float turn=comb(561.*pitch0+nick*.113);
            float rub=smoothstep(.047,.103,pitch0);
            vec3 c0=mix(vec3(.043,.044,.052),vec3(.146,.073,.029),dry);
            c0*=.873+.13*turn+.361*bruise+.491*nick;
            fill=c0*(.59+.48*sky0)+cool*(.058*gleam+.031*meniscus+.124*edge);
            sun=noon*(c0*facing+.197*rim+.23*meniscus+.617*pow(sat(dot(ray,light)),31.));
        }else{
            float lube=gauss((abs(uv.y)-.0051)/.0021);
            float reflected0=gauss((ray.y-.631-.084*oil)/.117);
            float small0=gauss((ray.z-.174-.547*ray.y)/.044);
            float scale0=spindle?.63:(pin0?.48:.275);
            fill*=scale0;
            sun*=scale0;
            fill+=vec3(.123,.059,.0143)*(.31+.671*oil+.281*nick)*(.71+.83*lube);
            fill+=cool*(.167*reflected0+.087*small0)*(.941+.691*nick);
            sun+=noon*(.219*small0+.264*pow(sat(dot(ray,light)),37.));
        }
        if(abs(windowX)<7.){fill=vec3(.089,.092,.094);sun=vec3(.138,.14,.15)*facing;}
    }else if(mat==2&&uv.x>16.){
        vec3 bent;
        vec3 body=ashTree(uv,m,n,v,windowX,bent);
        float tap=sat(dot(bent,light));
        vec3 ray=reflect(-v,bent);
        float sky=smoothstep(-.14,.359,ray.y);
        float bounce=sat(-bent.x)*(.71+.29*sat(-bent.y));
        float gloss=.174*pow(sat(dot(ray,normalize(vec3(-.66,.219,.071)))),66.);
        fill=body*(cool*(.209+.167*sat(bent.y))+noon*(.274*bounce+.039))+.020*sky*cool;
        fill+=cool*(.023*edge+gloss*.467);
        float cutwax=sat((uv.x-22.)*.78);
        fill+=cutwax*noon*body*(.047+.127*smoothstep(.012,.091,uv.y))*(.713+.521*lace(uv*vec2(14.3,534.2)));
        fill+=cutwax*vec3(.351,.271,.159)*(.382+.299*lace(uv*vec2(49.,313.)))*gauss((uv.y-.081)/.0024);
        sun=noon*(body*(.033+.938*tap)+.391*pow(sat(dot(ray,light)),51.));
    }else if(mat==11){
        vec2 cell=uv*vec2(71.3,981.);
        float grain0=lace(cell)+.372*lace(uv*vec2(289.,1396.));
        float stripe=lace(uv*vec2(28.,191.));
        vec3 body=mix(vec3(.652,.313,.081),vec3(1.,.873,.533),sat(.661+.417*stripe+.374*grain0));
        fill=body*(.357*cool+.11*noon+.137*sat(-n.x))*(.837+.371*grain0+.276*stripe)*(.827+.33*sat(n.y+.267));
        sun=body*noon*(.14+.79*facing+.173*edge);
    }else if(mat==14){
        fill=dome(-v);
    }else if(mat==2||mat==7){
        vec2 local=uv;
        if(mat==7)local=vec2(m.z,m.x+m.y*.47);
        if(mat==7&&m.z< -173.)local=vec2(m.y,m.x*.83+m.z*.64);
        vec3 grain0=shedWood(local,mat==7?.82:.073);
        if(mat==11)grain0=vec3(.819,.627,.323)*(.927+.243*lace(local*148.3));
        float varnish=mat==7?.094:.594;
        fill=grain0*cool*(.24+.19*sat(n.y))+.03*varnish;
        sun=grain0*noon*(.064+facing)+noon*varnish*(.67*pow(glaze,74.)+.152*edge);
    }else if(mat==6){
        float polish=lace(m.xz*vec2(336.,2.61))+.51*lace(m.xz*vec2(117.4,13.69));
        float swarf=smoothstep(.17,.541,lace(m.xz*vec2(83.4,16.73))+.521*polish);
        float rim=gauss((abs(m.x)-.035)/.0029);
        vec3 steel=mix(vec3(.044,.041,.043),vec3(.168,.087,.042),swarf);
        vec3 ray=reflect(-v,n);
        fill=steel*.58+vec3(.447,.563,.678)*(.069+.049*polish+.252*rim);
        sun=noon*steel*(.39+facing)*(.971+.37*polish)+cool*.16*rim;
    }else if(mat==13){
        float crimp=lace(uv*12.);
        vec3 old=mix(vec3(.154,.146,.072),vec3(.491,.33,.147),uv.x);
        vec3 bloom=mix(old,vec3(.754,.539,.237),.61*uv.y);
        fill=bloom*cool*(.123+.378*uv.y);
        sun=bloom*noon*(.068+.537*sat(abs(dot(n,light)))+.131*crimp);
    }else if(mat==9){
        float hem=smoothstep(.854,.973,uv.x)+smoothstep(.871,.982,abs(uv.y));
        vec3 red=mix(vec3(.712,.036,.016),vec3(.981,.386,.087),sat(.74*hem));
        float fibre=comb(uv.x*256.16)+comb(uv.y*106.17);
        fill=red*(.347+.041*fibre+.084*sat(n.y)+.273*edge);
        sun=red*noon*(.131+.623*sat(abs(dot(n,light))));
    }else if(mat==10){
        float weave=lace(uv*173.)+.231*comb(uv.y*153.);
        vec3 tape=vec3(.852,.788,.618)*(.894+.178*weave);
        fill=tape*cool*.351;
        sun=tape*noon*(.14+.738*facing);
        if(uv.x>13.4&&uv.x<22.34){
            // Folded selvedge. Frayed ends and needle holes are modelled.
            float fineA=lace(uv*vec2(286.,1782.));
            float fineB=lace(uv*vec2(1918.,753.));
            float slub=lace(uv*vec2(42.,238.));
            // Unbleached tape, 0.282 x 0.294 mm lay. The pitch varies with
            // sizing and hand pressure. Modulate each alternating crown.
            vec2 rib=vec2(uv.x/.0002816,uv.y/.0002938);
            float offx=lace(uv*vec2(737.,61.2));
            float offy=lace(uv*vec2(71.7,694.));
            rib+=vec2(.272*offx+.168*fineB+.192*slub,.316*offy+.152*fineA-.216*slub);
            float a=comb(rib.x),b=comb(rib.y);
            float pass=comb(rib.x*.5)*comb(rib.y*.5);
            float cord=mix(a,b,.5+.5*pass);
            float k0=smoothstep(.09,.81,-a)*smoothstep(.09,.81,-b);
            vec3 nap=vec3(.76,.607,.411)*(.931+.287*slub+.307*fineA+.23*fineB+.147*offx+.125*offy+.136*cord-.209*k0);
            float h=.0000692*fineA+.000107*fineB+.000085*cord-.000122*slub-.000023*k0;
            vec3 tilt=relief(m,h,n,1.54);
            // W is the distance along the roll. Contact and the two little
            // compressions sit under the same pitch and lay as the sewing.
            float d=uv.y*1000.;
            float z=(uv.x-15.877+.877-.17*1.4142)*1000.;
            float stitch=bar((z-.184-(d-25.56)*.205)/4.22844)*4.22844;
            float pin=gauss((d-26.012)/.457)+gauss((d-31.25)/.527);
            float line0=gauss((d-28.281)/3.33)*gauss(stitch/.412);
            float bite=gauss(stitch/.491)*pin;
            float welt=gauss((d-27.846)/.581)+gauss((d-36.416)/.528);
            float oc=(.813+.206*sat(tilt.y))*(1.-.383*welt-.196*gauss((d-31.41)/1.71));
            oc*=max(.19,1.-.541*bite-.575*line0);
            fill=oc*cool*nap*(.263+.124*sat(tilt.y)+.093*sat(tilt.x));
            fill+=oc*vec3(.098,.067,.043)*edge*sat(dot(-tilt,light));
            sun=oc*(nap*noon*(.038+.991*sat(dot(light,tilt)))+.169*noon*edge);
            if(uv.x>16.91){
                float fuzz=comb(uv.x*1429.71-uv.y*.661+.121*fineA);
                float drape=lace(uv*vec2(201.,4.11));
                vec3 yarn=vec3(.873,.704,.461)*(1.+.171*slub+.187*fineB+.114*offx);
                vec3 spun=relief(m,.0000642*fineA+.000047*fuzz,n,.983);
                float joins=sat(.667+.347*spun.y);
                fill=yarn*(cool*.264+noon*.083)+(.051+.068*fuzz)*noon*edge;
                fill*=joins*(1.04+.181*drape+.199*fuzz);
                sun=noon*yarn*(.097+1.031*sat(dot(light,spun)))+.34*noon*edge;
                if(uv.x>18.731&&uv.x<18.816){
                    fill+=vec3(.369,.222,.131);
                    sun+=noon*vec3(.892,.648,.342)*(.61+.461*edge);
                }
                if(uv.x>19.61&&uv.x<19.81){
                    fill+=vec3(.179,.126,.086);
                    sun+=noon*vec3(.676,.45,.257);
                }
            }
        }
        if(uv.x>40.){
            // The cloth wraps over the two vertical perimeter frames.
            // On a turn, light grazes the top return of the canvas.
            vec2 cp=uv-vec2(42.244,2.944);
            float weft=lace(cp*vec2(16.68,59.1));
            float wear0=lace(cp*vec2(3.49,12.74))+.396*weft;
            float tape0=gauss((cp.y+.196)/.023);
            float stayShade=gauss((cp.y+.174)/.016);
            float outside=gauss((abs(cp.x)-.628)/.033)+gauss((abs(cp.y-.006)-.252)/.026);
            float turn=gauss((cp.x+.63)/.106)+gauss((cp.x-.629)/.081);
            float doubler36=turn*gauss((cp.y+.201)/.062);
            float roll=sin(cp.y*24.7+wear0+.7*cp.x)*gauss((cp.y-.194)/.091);
            float hem0=comb(cp.x*31.)*outside;
            vec3 linen=vec3(.893,.761,.512)*(.967+.107*wear0+.058*weft-.323*stayShade+.099*roll);
            linen*=1.-.211*outside+.123*tape0+.07*hem0-.217*doubler36;
            fill=linen*(.294*cool+.207*noon+.093*sat(n.z));
            sun=linen*noon*(.093+.893*facing);
        }
    }else if(mat==12){
        float f=lace(uv*119.)+.41*lace(m.xz*23.);
        vec3 grit=mix(vec3(.287,.168,.087),vec3(.734,.485,.316),sat(.621+f));
        fill=grit*cool*(.231+.261*sat(n.y));
        sun=grit*noon*facing+.397*noon*pow(glaze,41.);
        if(m.y>.009&&m.z< -40.)fill+=grit*noon*(.261+.281*sat(n.z))+.173*edge;
    }else{
        float wear=lace(uv*vec2(36.1,47.))+lace(uv*239.);
        float ox=lace(uv*19.23)+wear*.217;
        vec3 gun=vec3(.069,.073,.077);
        if(mat==4)gun=vec3(.033,.043,.053);
        if(mat==5)gun=vec3(.791,.378,.087);
        if(mat==8)gun=vec3(.033,.031,.031);
        vec3 raw=gun*(.824+.411*ox+.127*wear);
        vec3 ray=reflect(-v,n);
        float h=smoothstep(-.1,.484,dot(ray,upG));
        float flash=gauss((ray.y-.242-.073*wear-.2*ray.x)/.14);
        float g=mat==8?.41:1.;
        fill=raw*cool*(.46+.936*h)+cool*(.023+.147*edge+.116*flash)*g;
        sun=noon*raw*facing+noon*g*(2.678*pow(glaze,61.)+.056*h+.26*flash);
        if(mat==5){fill+=vec3(.419,.203,.037)*(.086+.671*h+.883*flash);fill*=1.+.246*wear+.181*ox;fill+=vec3(.538,.339,.143)*gauss((ray.z-.477-.093*wear)/.203);}
        if(mat==4){
            fill*=.524;
            sun+=cool*.236*gauss((ray.z-.541)/.119);
        }
    }
    if(mat!=14){
        // One oiled bearing, including fixings. Dark underneath the joint.
        if((mat==3||mat==4||mat==5||mat==8)&&uv.x> -19.){
            float polish=lace(uv*vec2(51.36,347.71))+.48*lace(uv*728.);
            float thin0=gauss((reflect(-v,n).x+.573+.071*polish)/.064);
            float tarnish0=mat==5?.47:.77;
            fill*=tarnish0*(1.+.153*polish);
            sun*=tarnish0*(1.+.147*polish);
            fill+=.034*edge*cool+.047*thin0;
            sun+=noon*.118*thin0;
        }
        float extinction=1.-exp(-r*(.00107+.00093*smoothstep(29.,223.,r)+.00397*smoothstep(320.,565.,r)));
        vec3 haze=mix(vec3(.253,.394,.567),vec3(.731,.757,.789),smoothstep(196.,481.,r));
        if(mat==0&&uv.y<-.178){
            float sea=sat(-.5*uv.y);
            extinction=mix(extinction,.173+.715*smoothstep(318.,705.,r),sea);
            haze=mix(haze,vec3(.482,.586,.707),sea);
        }
        float houseZone=(1.-smoothstep(18.,32.,distance(m.xz,vec2(63.,-118.))));
        float boards=houseZone*(mat==0?.0:1.);
        float interior=(1.-smoothstep(-.93,2.82,campAxes(m-vec3(58.,.109,-121.),.301).z));
        if(boards>.001){
            float facet=sat(dot(n,light));
            float lintel=sat(dot(n,upG));
            fill*=1.-interior*.889;
            sun*=1.-interior*.959;
            if(mat==7||mat==2){
                fill+=vec3(.081,.057,.03)*(.34+.813*facet)*(1.-interior);
                sun+=vec3(.379,.306,.193)*(.071+facet)*(1.-interior);
            }
            if(mat==8){
                fill+=vec3(.046,.043,.039)*lintel;
                sun+=vec3(.113,.102,.077)*lintel*facet;
            }
        }
        if(mat==0){
            float foot=1.-smoothstep(.017,.087,length((m.xz-vec2(-1.068,-1.763))*vec2(1.,.78)));
            fill*=1.-.561*foot;
            sun*=1.-.391*foot;
            float cloud0=smoothstep(.213,.833,lace(m.xz*.27+vec2(.37,.0))+.347*lace(m.xz*.516));
            sun*=1.-.367*cloud0;
        }
        extinction*=1.-houseZone*.389-.192*boards;
        fill*=1.-.273*occlusion;
        sun*=1.-.932*occlusion;
        fill=mix(fill,haze,extinction);
        sun*=1.-extinction;
    }
