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
float railSun(vec2 a){
    float blade=smoothstep(-18.16,-18.,a.y)*(1.-smoothstep(.784,1.003,a.y));
    float toe=1.-smoothstep(.023,.112,abs(a.x));
    float wood=smoothstep(-.311,-.278,a.x)*(1.-smoothstep(-.109,-.059,a.x));
    float sleepZ=bar((a.y-.316)/1.508)*1.508;
    float beam=gauss((sleepZ-.089)/.053)*(1.-smoothstep(.38,.532,abs(a.x)));
    return sat((.59*toe+.923*wood+beam*.726)*blade);
}
void shore(vec3 n0,vec3 v,vec3 p,float dist0,out vec3 a,out vec3 b){
    vec2 k=p.xz;
    float x=k.x,z=k.y;
    float sea=1.-smoothstep(-112.,-97.,z-.16*x+3.41*sin(.119*x));
    vec2 land=mat2(.853,-.522,.522,.853)*k;
    float bank=lace(land*vec2(.126,.173));
    float drag=lace(land*vec2(.378,.932)+.81*bank);
    float tide=lace(k*1.74+.37*drag);
    float rise=lace(land*vec2(3.2,9.29)+.13*tide);
    float salt=lace(k*51.33);
    float micron=lace(k*374.1);
    float wind=land.y*8.391+.83*lace(land*vec2(1.1,2.782))+2.37*drag+.41*rise;
    float rip=comb(wind);
    float sharp=comb(2.*wind+.12)+.41*comb(3.*wind);
    float curls=smoothstep(-.35,.346,bank+.45*drag)*(.918+.25*rise);
    float outcrop=smoothstep(.27,.624,drag*.52+.471*tide+rise*.286);
    float small=smoothstep(.117,.675,salt*.61+.47*micron+rise*.217);
    float windcut=curls*(.821*rip+.436*sharp);
    float hull=gauss((x+.394*sin(z*1.3)-.137)/1.032)*smoothstep(-21.,-15.,z);
    float imprint=gauss((x+.547-.047*drag)/.081)+gauss((x-.728+.041*rise)/.096);
    float curl=(1.-.804*hull)*windcut;
    float height=.0191*tide+.03*drag+.0075*curl+.0096*rise+.00171*salt+.00047*micron-.0131*outcrop;
    vec3 n1=relief(p,height,n0,.731);
    vec3 base=mix(vec3(.421,.294,.194),vec3(.897,.707,.464),sat(.433+.68*bank+.357*tide+.416*drag));
    base=mix(base,vec3(.286,.144,.066),outcrop*.614);
    float detail=.877+.127*tide+.134*rise+.249*salt-.163*small+.146*micron+.084*curl;
    detail*=1.-.252*imprint*hull;
    float soft=gauss((land.y-27.5)/12.31);
    base=base*detail*(1.-.074*soft);
    float barchan=lace(land*vec2(.342,1.377)+vec2(.121*drag,.428*tide));
    float ridge=smoothstep(.053,.487,barchan+.531*rise+.193*salt);
    float soil=gauss((x-14.2+.183*z+2.*tide)/6.83)+gauss((z+53.1-1.54*tide)/6.33);
    float flick=lace(land*vec2(14.1,37.1)+drag);
    float litter=smoothstep(.218,.693,drag*.36+flick+.411*rise+.286*tide);
    base=mix(base,vec3(.092,.071,.028),sat((.783*soil+.109)*litter+.116*ridge));
    float def=tide+.466*rise+.217*flick;
    float tail=gauss((x-2.76-.048*z+2.34*drag+.388*rise)/.527);
    base*=1.-.48*tail*litter-.11*tail*def;
    base*=1.+.127*ridge-.127*barchan;
    a=base*cool*(.147+.222*sat(n1.y));
    b=base*noon*(.046+.974*sat(dot(n1,light)));
    float glint=smoothstep(.327,.682,micron+.372*salt);
    float angle=pow(sat(dot(reflect(-v,n1),light)),24.);
    b+=noon*.13*glint*(angle+.311);
    float line0=railSun(k);
    float watch=gauss((x+2.386-1.124*(z+23.94))/.062)*smoothstep(-24.9,-24.75,z)*(1.-smoothstep(-24.02,-23.918,z));
    a*=1.-.27*line0;
    b*=1.-.89*max(watch,line0);
    if(sea>.01){
        float waves=lace(k*vec2(.23,2.66)+.119*bank);
        float rows=smoothstep(.108,.471,waves+.217*bank+.214*comb(z*3.31+.89*drag));
        float sheen=gauss((z+103.-.16*x+2.*drag)/6.);
        vec3 grey=mix(vec3(.047,.137,.213),vec3(.293,.381,.416),sat(.567+waves*.737));
        a=mix(a,grey+vec3(.31,.339,.356)*(.577+sheen)*rows,sea);
        b*=1.-sea;
    }
}
float markContact(vec2 p,float t,float terms){
    // A narrow wake in the surface, measured from the actual port-tip
    // trajectory. Larger shadows are geometric. This is the penumbra of
    // the closing gap and the furrow left in the sand.
    float drop=clamp(t-2466.5,0.,5.94);
    float left=-6.528-.0499*drop-.0014*drop*drop;
    float z=-42.136-.1541*drop+.00537*drop*drop;
    float lead=max(.0,2466.5-t);
    float aft=max(.0,t-2472.44);
    vec2 c=vec2(left+.034*lead-.076*aft,z+.148*lead-.018*aft);
    float sep=max(lead*.173,.067*aft);
    float radius=.048+.471*sep;
    vec2 j=(p-c)/vec2(radius,radius*1.81);
    float grip=gauss(length(j))*.931*exp(-19.61*sep);
    float q=clamp(-p.y-42.136,.0,.716);
    float u=p.x+6.528+.247*q+.302*q*q+.009*terms;
    float shank=smoothstep(.0,.052,-p.y-42.086)*smoothstep(z-.152,z+.092,p.y);
    float scrape=(.341*gauss(u/.028)+.091*gauss(u/.054)-.079*gauss((u-.043)/.012))*(1.+.574*terms);
    float wake=shank*scrape*smoothstep(2466.5,2467.3,t);
    return min(.921,grip+wake);
}
// @fabric
    float lam=.918,tau=.747,ib=.68,self=.074,curl=.113*(1.-nv),hair=.018;
// @base
    vec3 fill=vec3(.0),sun=vec3(.0);
    vec3 m=P*12.+vec3(.0,.0,-21.48);
    float r=12.*length(eye-P);
    float facing=sat(dot(n,light));
    float edge=pow(1.-sat(nv),3.);
    float occlusion=mat==14||windowX<.0?.0:maskShadow(mat==0?.000119:.000161);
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
        shore(n,v,m,r,fill,sun);
        if(abs(windowX)>2456.){
            float dip=markContact(m.xz,abs(windowX),lace(m.xz*168.3));
            fill*=1.-.96*dip;
            sun*=1.-dip;
        }
    }else if(mat==14){
        fill=dome(-v);
    }else if(mat==2||mat==7||mat==11){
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
        if(mat==5)gun=vec3(.551,.219,.046);
        if(mat==8)gun=vec3(.033,.031,.031);
        vec3 raw=gun*(.824+.411*ox+.127*wear);
        vec3 ray=reflect(-v,n);
        float h=smoothstep(-.1,.484,dot(ray,upG));
        float flash=gauss((ray.y-.242-.073*wear-.2*ray.x)/.14);
        float g=mat==8?.41:1.;
        fill=raw*cool*(.46+.936*h)+cool*(.023+.147*edge+.116*flash)*g;
        sun=noon*raw*facing+noon*g*(2.678*pow(glaze,61.)+.056*h+.26*flash);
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

