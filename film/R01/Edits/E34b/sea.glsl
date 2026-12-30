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

const vec3 upG=vec3(0.,.995611,.093586);
const vec3 noon=vec3(1.234,1.004,.743);
const vec3 cool=vec3(.648,.831,1.141);
const vec3 rust=vec3(.432,.071,.021);
float bar(float u){return abs(fract(u+.5)-.5);}
float fine(float f){return 1.-smoothstep(.17,.72,fwidth(f));}
vec3 dome(vec3 r) {
    // A low, cool, broken line of December cloud over the water.
    float h=asin(clamp(dot(r,upG),-.97,.999));
    float yaw=atan(r.x,-r.z);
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
vec3 ashTree(vec2 t,vec3 p,vec3 n,vec3 v,float when0,out vec3 bent){
    float s=t.x-20.;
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
    float bruised=1.-smoothstep(.003,.028,p.y+.0021*grain0);
    core*=1.-.49*bruised;
    core+=vec3(.19,.079,.03)*bruised*smoothstep(.28,.724,grain0+bark*.411+fibre*.381);
    // Open a pair of fine grain checks only under load. Both halves
    // used to meet here. Do not announce the failure before it happens.
    float weight=smoothstep(2471.781,2472.21,abs(when0));
    float check0=gauss((w.y-.0452-.036*s-.00071*run+.00016*fibre)/.00051);
    check0+=.828*gauss((w.y-.0721-.062*s+.0017*run+.00013*bark)/.00041);
    check0+=.742*gauss((w.y-.0181+.014*s-.0009*grain0+.00024*fibre)/.00074);
    check0*=weight*(1.-smoothstep(.02,.139+.028*run,abs(s)));
    float peel=weight*gauss((w.y-.0471-.039*s-.00063*run)/.00097)*gauss((s-.018)/.061);
    core=core*(1.-.743*check0)+vec3(.587,.292,.137)*peel;
    bent=relief(p,h-.00027*cut-.00024*shallow-.00069*check0+.00026*peel,n,.813);
    return core;
}
void beach(vec3 n,vec3 v,vec3 p,vec2 press,out vec3 fill,out vec3 sun) {
    vec2 k=p.xz;
    vec2 land=mat2(.853,-.522,.522,.853)*k;
    float dry=lace(land*vec2(1.9,.95));
    float swell=lace(land*vec2(4.2,6.14)+.813*dry);
    float rift=lace(land*vec2(9.12,13.44)+1.37*swell);
    float grit=lace(k*65.53+.67*rift);
    float fleck=lace(k*237.12+.841*grit);
    float quartz=lace(k*983.14);
    float salt=lace(k*1691.4+.621*grit);
    float ridge=land.y*6.13+.781*dry+.27*swell+.106*rift;
    float waves=comb(ridge)-.224*comb(2.*ridge+.271);
    float roll=waves*smoothstep(-.2,.413,dry+.331*swell);
    float pock=smoothstep(.227,.73,grit+.38*fleck);
    float f=.0022*swell+.00211*rift+.0036*roll+.000812*grit+.00047*fleck+.000223*quartz+.000117*salt-.00131*pock;
    vec3 normal=relief(p,f,n,.77);
    float dig=sat(press.x+.09*grit*press.x);
    vec3 ochre=mix(vec3(.393,.237,.123),vec3(.857,.657,.413),sat(.48+.393*dry+.377*swell+.219*rift+.14*roll));
    vec3 wet=mix(vec3(.181,.084,.033),vec3(.513,.279,.107),sat(.473+.596*grit+.391*rift));
    vec3 c=mix(ochre,wet,dig);
    c*=.978+.103*rift+.152*grit+.185*fleck+.319*quartz+.167*salt-.271*pock;
    float shimmer=smoothstep(.364,.642,quartz+.37*fleck);
    c=mix(c,vec3(.877,.758,.549),.49*shimmer);
    float iron=smoothstep(.376,.61,-fleck-.643*quartz);
    c*=1.-.558*iron;
    float pit=sat(.49*dig+.53*press.y);
    fill=c*cool*(.147+.232*sat(normal.y))*(1.-.33*pit)*(1.-.61*press.y);
    sun=noon*(c*(.024+.978*sat(dot(normal,light)))+.39*shimmer*pow(sat(dot(reflect(-v,normal),light)),21.))*(1.-.78*press.y);
}
// @fabric
    float lam=.918,tau=.747,ib=.68,self=.074,curl=.113*(1.-nv),hair=.018;
// @base
    vec3 fill=vec3(.0),sun=vec3(.0);
    vec3 m=P*12.+vec3(-2.358,.0,-45.072);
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
    }else if(mat==0){
        beach(n,v,m,uv,fill,sun);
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
        sun=noon*(body*(.033+.938*tap)+.391*pow(sat(dot(ray,light)),51.));
    }else if(mat==11 && uv.x>8.){
        // End grain. The line of the earlywood curves across the exposed
        // face and becomes an opening where the fibres have pulled free.
        vec2 w=uv-vec2(10.,0.);
        vec2 heart=w-vec2(.117,-.060);
        float roll=lace(w*19.81);
        float ray=length(heart*vec2(1.11,.82))+.0016*roll;
        float check=atan(heart.y,heart.x)*.172-.0024*roll;
        float early=comb(ray*143.23+.19*roll+.26*sin(47.*ray));
        float thin=lace(vec2(517.*check,38.2*ray));
        float pore=lace(w*688.+.36*thin);
        float dent=smoothstep(.284,.592,thin+.263*pore+.177*early);
        float split=gauss((check-.431+.00021*pore)/.00051)*smoothstep(.092,.149,ray)
             +gauss((check-.476+.00024*pore)/.00036)*smoothstep(.105,.142,ray);
        float break0=.00027*early+.00069*thin-.001*dent-.00194*split+.00027*pore;
        vec3 bx=relief(m,break0,n,.86);
        float shadow0=.58+.374*smoothstep(.0,.041,w.y+.006*thin);
        vec3 sap=mix(vec3(.564,.309,.079),vec3(.978,.826,.502),
             sat(.613+.297*roll+.184*early+.474*thin+.213*pore-.362*dent));
        sap*=shadow0*(1.-.57*dent-.748*split)*(.939+.291*pore+.243*thin);
        fill=sap*(.344*cool+.097*noon+.106*sat(-bx.x));
        sun=sap*noon*(.071+.847*sat(dot(light,bx))+.143*edge);
    }else if(mat==11){
        vec2 cell=uv*vec2(71.3,981.);
        float grain0=lace(cell)+.372*lace(uv*vec2(289.,1396.));
        float stripe=lace(uv*vec2(28.,191.));
        vec3 body=mix(vec3(.652,.313,.081),vec3(1.,.873,.533),sat(.661+.417*stripe+.374*grain0));
        fill=body*(.357*cool+.11*noon+.137*sat(-n.x))*(.837+.371*grain0+.276*stripe)*(.827+.33*sat(n.y+.267));
        float vein=pow(sat(.381-.997*grain0-.369*stripe),3.);
        float slip=gauss((comb(uv.y*441.+.137*stripe)-.641)/.276)*sat(.74+grain0);
        fill*=1.-.483*vein+.13*slip;
        sun=body*noon*(.12+.722*facing+.163*edge)*(1.-.57*vein+.113*slip);
    }else if(mat==14){
        fill=dome(-v);
    }else if(mat==2||mat==7){
        vec2 local=uv;
        if(mat==7)local=vec2(m.z,m.x+m.y*.47);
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
        fill=mix(vec3(.578,.023,.009)*.64,vec3(.598,.373,.123),smoothstep(.78,1.,uv.x));
        sun=rust*noon*(.35+facing);
    }else if(mat==10){
        float weave=lace(uv*173.)+.231*comb(uv.y*153.);
        vec3 tape=vec3(.852,.788,.618)*(.894+.178*weave);
        fill=tape*cool*.351;
        sun=tape*noon*(.14+.738*facing);
    }else if(mat==12){
        float f=lace(uv*119.)+.41*lace(m.xz*23.);
        vec3 grit=mix(vec3(.287,.168,.087),vec3(.734,.485,.316),sat(.621+f));
        fill=grit*cool*(.231+.261*sat(n.y));
        sun=grit*noon*facing+.397*noon*pow(glaze,41.);
        if(abs(windowX)>2466.5&&m.y>.007&&m.z< -40.)fill+=grit*noon*(.261+.281*sat(n.z))+.173*edge;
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
        float extinction=1.-exp(-r*(.00254+.00315*smoothstep(29.,129.,r)));
        vec3 haze=mix(vec3(.237,.342,.481),vec3(.69,.683,.669),smoothstep(68.,281.,r));
        fill*=1.-.273*occlusion;
        sun*=1.-.932*occlusion;
        fill=mix(fill,haze,extinction);
        sun*=1.-extinction;
    }
    if(abs(windowX)>2532.5){
        float fall=.864-.043*(abs(windowX)-2533.);
        fill=vec3(.000713,.001022,.001615)*fall;
        sun=vec3(.0);
    }
