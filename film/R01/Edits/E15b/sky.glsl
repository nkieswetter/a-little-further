// @helpers
const float TA=6.28318530718;
float gauss(float a){return exp(-a*a);}
float aa(float x){return 1.-smoothstep(.21,.911,abs(fwidth(x)));}
float delta(vec2 p){return grain(p)-.5;}
vec4 curlChart(vec2 p,float lineZ){
    // The footprint comes from the continuous parameter everywhere.
    // A wrapped guard protects four octaves of mip filtering.
    vec2 span=vec2(.234375,.46875);
    vec2 d0=dFdx(p),d1=dFdy(p);
    vec2 coord=vec2(.5078125,lineZ+.015625)+fract(p)*span;
    float footprint=max(length(d0),length(d1))*960.;
    float lod=clamp(log2(max(footprint,1.)),.0,4.25);
    vec4 q=textureLod(die,coord,lod);
    return mix(q,(lineZ==.0?vec4(.5):vec4(.319,.485,.417,.344)),smoothstep(17.,48.,footprint));
}
vec4 fur(vec2 p){return curlChart(p,0.)-.5;}
vec3 brokenShore(vec2 p,vec3 r,vec3 sky,float rough){
    vec2 map=vec2(.75,.0)+(p+vec2(88.,116.))/vec2(512.,256.);
    vec2 dir=r.xz/vec2(512.,256.);
    vec2 q=(p+vec2(24.,-11.))/vec2(63.,126.);
    float local=1.-smoothstep(.827,.999,max(abs(q.x),abs(q.y)));
    if(local<.001)return sky;
    float earth=.0,leaf=.0;
    float rise=max(.0,r.y);
    // Sample one height and one broken vegetation layer. Gaps under the
    // heads matter. The camera can see the sky below a leaning willow.
    for(int i=0;i<19;i++){
        float l=float(i);
        float d=.182+.391*l+.029*l*l+.0042*l*l*l;
        vec2 uv0=map+d*dir;
        vec4 a=textureLod(die,clamp(uv0,vec2(.751,.001),vec2(.999)),.267+rough*.934+.029*d);
        float h=a.x*18.-6.;
        float level=rise*d;
        earth=max(earth,smoothstep(.017,.168,h-level));
        float gate=smoothstep(-.066,.36,a.g*20.-level)*(1.-smoothstep(.03,.249,a.b*20.-level));
        leaf=max(leaf,gate*a.w);
    }
    vec3 silt=mix(vec3(.092,.063,.043),vec3(.037,.061,.028),smoothstep(.047,.243,rough));
    vec3 echo=mix(sky,silt,.896*earth);
    echo=mix(echo,vec3(.023,.063,.041)+.026*rough,clamp(leaf*1.052,.0,.928));
    return mix(sky,echo,local);
}
float sqx(float q){return q*q;}
vec3 limb(vec3 n,vec3 point,float q,float a){
    vec3 i=dFdx(point),j=dFdy(point);
    vec3 b=cross(j,n),c=cross(n,i);
    float h=dot(i,b);
    vec3 der=sign(h)*(dFdx(q)*b+dFdy(q)*c)/max(abs(h),.0000000003);
    return normalize(n-der*a/(1.+length(der)*a*.94));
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
        float kernel=max(.0,1.-dot(a,a)*.689);
        kernel*=kernel;
        m+=step(texelFetch(depth,rng+ivec2(i,j),0).r,z)*kernel;
        mass+=kernel;
    }
    return m*(1.-smoothstep(.94,.998,edge))/mass;
}
// Transfer the measured angular width of the preceding light into the
// narrower light window of the two figures. The water and its clock do
// not move. The integration acts on light space depth, never on colour.
float sharedBank(float margin,float time){
    if(time>=1278.)return eclipse(margin);
    vec3 pos=L.xyz/L.w*.5+.5;
    float edge=2.*max(abs(pos.x-.5),abs(pos.y-.5));
    if(edge>.992||pos.z>.999||pos.z<.001)return 0.;
    float z=pos.z-margin;
    vec2 coord=pos.xy*2048.-.5;
    ivec2 rng=ivec2(floor(coord));
    vec2 frac=fract(coord);
    float defocus=1.-smoothstep(1254.24,1278.,time);
    float inv=mix(1.204732,5.55,defocus);
    float coeff=1./(inv*inv);
    int count=int(ceil(inv));
    float cover=.0,mass=.0;
    for(int j=1-count;j<=count;j++)for(int i=1-count;i<=count;i++){
        vec2 a=vec2(i,j)-frac;
        float k=max(.0,1.-dot(a,a)*coeff);
        cover+=step(texelFetch(depth,rng+ivec2(i,j),0).r,z)*k*k;
        mass+=k*k;
    }
    return cover*(1.-smoothstep(.94,.998,edge))/mass;
}
vec3 heaven(vec3 r){
    float slope=max(.0,r.y);
    float air=exp(-slope*6.72);
    vec2 card=r.xz/(slope+.158);
    vec4 w=fur(card*.031);
    float sky=.461*w.x+.47*w.y+ .43*fur(card*.012).x+.21*w.z;
    float plume=smoothstep(.03,.32,sky+.09*sin(r.x*6.-r.z*3.94)-.31*slope);
    float core=pow(sat(dot(r,light)),8.);
    vec3 c=mix(vec3(.129,.327,.627),vec3(.944,.976,.993),air);
    return c+vec3(.5,.411,.29)*core+vec3(.54,.499,.437)*plume;
}
vec3 stones(vec2 p,float t){
    vec4 warp=fur(p*.0413);
    vec2 q0=mat2(.884,.467,-.467,.884)*p+.231*warp.xy;
    vec4 q=curlChart(q0*.276,.5);
    vec4 q2=curlChart(mat2(.43,-.903,.903,.43)*q0*.693,.5);
    float sunlit=clamp(.93+1.48*(q.r-.39),.441,1.36);
    float bank=smoothstep(-.09,.25,warp.y+warp.z*.391);
    vec3 mixin=mix(q.gba,q2.gba,.529*bank);
    mixin*=.97+warp.z*.38+warp.w*.18;
    return mixin*mixin*sunlit;
}
float dust(vec3 p){
    return fur(p.xz*.21+p.y*.19).z+.55*fur(p.xy*.354+p.z*.31).y;
}
// @fabric
    float lam=.89,tau=.5+.23*grain(uv*vec2(641.,19.3)),ib=.193,self=.192+.1*nv,curl=.143*pow(1.-nv,3.),hair=.009;
// @base
    vec3 fill=vec3(.0),sun=vec3(.0);
    vec3 pt=P*22.+vec3(-3.81,0.,-21.643);
    float t=abs(windowX);
    vec2 xz=pt.xz;
    float reach=length(P-eye)*22.;
    float unseal=smoothstep(939.,964.,t);
    vec3 honey=vec3(1.387,1.163,.847);
    vec3 vault=vec3(.251,.392,.638);
    float direct=max(dot(n,light),0.);
    vec3 sunlit=vec3(.0);
    float brake=.0;
    if(mat==6){
// @finish
        float region=1.-smoothstep(.945,.999,max(abs(pt.x/384.),abs((pt.z+114.)/384.)));
        vec4 loom=fur(xz*.00347);
        vec4 soil=fur(xz*.03645);
        vec4 seed=fur(pt.xz*vec2(.447,.696));
        float furrow=.34*loom.r+.29*loom.b+.22*soil.g+.143*seed.r+.156*seed.g;
        float dent=clamp(ink*1.31,0.,.978)*region;
        vec3 hedge=mix(vec3(.264,.319,.123),vec3(.51,.538,.253),sat(.57+loom.g+.91*furrow));
        vec3 grass=mix(hedge,pigment,region);
        grass=grass*grass*(.936+furrow+.219*soil.a+.081*soil.b);
        // Only the recently mown field has swathes. The next slope
        // changes under grazing, with close bites and long seed runs.
        float wheat=smoothstep(.379,.675,grass.r)*smoothstep(-.019,.084,grass.r-grass.g+.047);
        float strip=pt.x-2.7*sin(.119*pt.z+.011*pt.x)+.016*sqx(pt.z-64.)-.091*sin(.52*pt.z+.12*pt.x);
        float cut=strip/1.69+.032*soil.r+.041*seed.b;
        float hay=gauss((fract(cut+.5)-.5)/.122)*aa(cut);
        float driven=gauss((fract(cut+.628)-.5)/.065)*aa(cut);
        float sle=gauss((pt.z-62.)/18.)*gauss((pt.x+3.)/28.);
        vec2 tuft=mat2(.687,.726,-.726,.687)*pt.xz;
        vec4 skin=fur(tuft*vec2(.09,.756)+soil.ba*.037);
        vec4 grazed=fur(pt.xz*.142+.023*loom.yw);
        float wheel=pt.x*.142+pt.z*.04+loom.x*.137;
        grass*=.991+.193*furrow+.136*soil.g+.153*seed.g;
        grass+=vec3(.032,.032,.014)*smoothstep(.231,.51,seed.b+soil.b*.43+soil.g*.33);
        grass*=.98+.022*cos(wheel*TA)*aa(wheel);
        grass*=.971+.177*grazed.w+.041*skin.g;
        grass*=vec3(1.022,1.034,.932);
        float row=smoothstep(-.066,.041,.025+sqrt(max(.0,grass.r))-sqrt(max(.0,grass.g)));
        float scythe=max(wheat,.83*row)*sle;
        grass*=1.+scythe*(-.172*hay+.119*driven+.079*cos(cut*TA)*aa(cut)+.192*skin.r);
        float chewed=(1.-row)*smoothstep(.06,.34,grazed.y+.377*loom.x+.22*skin.w);
        grass=mix(grass,grass*vec3(1.24,1.007,.887),.7*chewed);
        grass*=.95+.163*grazed.z+.071*skin.x;
        float bendWet=gauss((pt.z-19.)/9.7)*gauss((pt.x+3.)/8.);
        float marsh=(1.-smoothstep(.06,.41,pt.y+.044*grazed.x))*smoothstep(.116,.892,n.y);
        vec3 wetClay=mix(vec3(.124,.078,.044),vec3(.061,.073,.032),smoothstep(.16,.47,grazed.g+soil.x));
        float shingle=(1.-smoothstep(-.117,.084+.245*bendWet,pt.y+.071*soil.y+.016*seed.w+.052*skin.y))*(.28+.72*bendWet);
        vec3 shelf=mix(wetClay*(.88+.541*grazed.w),stones(xz,t)*1.17,sat(shingle));
        grass=mix(grass,shelf,max(marsh,shingle));
        float clod=fur(tuft*vec2(.107,.42)).g+.196*soil.b+.396*seed.a;
        float local=smoothstep(79.,181.,reach);
        vec3 blade=limb(n,pt,clod,.033);
        direct=mix(.21*direct+.79*sat(dot(blade,light)),direct,local);
        float cloud=1.-.573*smoothstep(.078,.447,loom.x+.567*fur(xz*.00091).y+.19*loom.y);
        float cover=windowX>.0?sharedBank(.00012,t):.0;
        float key=sat((direct+.19)*.916)*cloud*(1.-dent*.99);
        fill=grass*vault*(.681-.546*dent)+vec3(.006,.008,.012);
        sun=grass*honey*key;
        brake=cover;
    }else if(mat==12){
        float seconds=(t-1211.)*.033333333;
        float depthM=max(.0,uv.x);
        // Submerged changing bed. A shelf of rounded stones fanned
        // down-current. The submerged part never reaches the air.
        vec4 bedNoise=fur(xz*.0337);
        float sandlight=.59-.32*sin(xz.y*.346+xz.x*.14+2.13*bedNoise.w);
        float lane=xz.x+.9*sin(xz.y*.243)+.19*xz.y+bedNoise.g;
        float shelf=gauss((lane+1.)/3.41)+.56*gauss((lane+9.)/1.67);
        depthM*=1.-smoothstep(.31,1.25,depthM)*(.232+.577*sat(shelf*sandlight+.081*bedNoise.z));
        float water=1.-smoothstep(.03,2.69,depthM);
        float bank=smoothstep(-.2,4.8,uv.y);
        // The shear follows the spit. An advected long wave and broken
        // windlets travelling across it, distorted where the two meet.
        float tongue=gauss((pt.z-17.5)/9.1)*gauss((pt.x+4.4)/8.24);
        vec2 path=xz;
        float radius=length(xz-vec2(1.21,21.41));
        vec2 turn=normalize(vec2(.22+xz.y*.057,-1.));
        float roll=gauss((radius-7.2)/4.11);
        float speed=.381+.497*bank+.184*roll;
        vec2 p0=path-speed*turn*seconds;
        float wake=gauss(length((xz-vec2(-3.2,12.46))*vec2(.37,.226)));
        vec2 sep=xz-vec2(-3.2,12.46);
        float swing=wake*(1.463+.73*sin(seconds*1.672+.342*radius));
        p0+=mat2(cos(swing),sin(swing),-sin(swing),cos(swing))*sep-sep;
        vec4 modulate=fur((p0+vec2(-.45,.38)*seconds)*.01273);
        vec2 stream=p0+modulate.rg*.47;
        vec2 comb=mat2(.727,.686,-.686,.727)*stream;
        comb.x+=.59*sin(.26*comb.y+.29*seconds)+.13*sin(.93*comb.y+1.72*modulate.y);
        vec4 scale1=fur(comb*vec2(.044,.00943)+vec2(.021,.015));
        vec4 scale2=fur((comb+vec2(-.043,-.157)*seconds+.221*scale1.xy)*vec2(.1641,.0515));
        vec4 wind=fur((stream+vec2(-.671,.11)*seconds+scale1.zw*.085)*vec2(.291,.1421));
        float ridge=pt.z-16.02+.38*pt.x+3.2*sin(.135*pt.x-1.)+.281*(t-1219.)+2.01*modulate.y;
        float gust=gauss(ridge/(1.692+1.11*modulate.x))*smoothstep(1161.,1212.,t)*(1.-smoothstep(1251.,1284.,t));
        float lee=(.23+.77*bank)*(.864+.21*modulate.b+.219*scale1.a);
        vec2 rake=normalize(vec2(.513,-.883));
        vec2 sweep=mat2(.561,.828,-.828,.561)*(stream+scale1.wz*.18);
        vec4 wrinkle=fur(sweep*vec2(.083,.0191)-seconds*vec2(.033,.009));
        vec2 ripples=.102*scale1.xy+.042*scale2.rg+.021*scale2.ba+.067*wrinkle.zw;
        ripples+=rake*(.032*modulate.b+.029*scale1.r+.012*scale2.g);
        ripples+=.013*wind.rg+.029*modulate.wa;
        ripples*=.263+.951*lee;
        ripples+=gust*lee*(.23*wind.ba+.118*scale2.zw+.065*rake);
        float arc=radius*6.43+seconds*3.19+3.7*scale1.y+7.3*modulate.z;
        ripples+=tongue*(vec2(.006,.009)*sin(arc)*aa(arc/TA)+.019*wind.xy+.032*scale2.wz);
        vec3 surface=normalize(vec3(ripples.x,1.,ripples.y));
        vec3 r=reflect(-v,surface);
        float facing=sat(dot(surface,v));
        float fres=pow(1.-facing,3.71);
        float cover=windowX>.0?sharedBank(.000068,t):0.;
        vec3 sky=heaven(r);
        float ridgeLight=gauss((r.y-.26-.092*sin(3.27*r.x))/.132);
        sky=mix(sky,vec3(.588,.589,.536),.217);
        sky+=vec3(.583,.507,.417)*ridgeLight;
        float hills=smoothstep(.014,.187,r.y+.063*scale1.y+.012*wind.x);
        sky=mix(vec3(.087,.136,.099)*(.743+.443*scale1.w),sky,hills);
        vec3 reflected=brokenShore(xz,r,sky,.076+length(ripples)*3.);
        float obstacle=1.-sat(length(reflected)/(length(sky)+.001));
        // Local refraction through the gravel apron. Golden smalls
        // underneath, a green-brown wash, cold deep holes.
        vec2 refr=xz-(.571*v.xz+.65*ripples)*min(depthM,2.37);
        refr+=.032*(wind.rb+scale2.yx)*min(1.,depthM);
        vec3 bed=stones(refr,t);
        float silt=.53+.31*modulate.x+.17*scale2.z;
        bed*=vec3(1.26,1.343,.93)*(1.096+.58*silt);
        bed=mix(bed,bed*vec3(.389,.72,.539),smoothstep(.1,.47,modulate.x+scale1.z*.832));
        float sunPath=exp(-1.74*depthM);
        vec3 trans=exp(-vec3(1.037,.764,.791)*depthM);
        float net=gauss((scale2.y+.721*scale1.x+.216*wind.z)/.072);
        float lace=gauss((scale1.z+.631*wrinkle.g-.341*wind.a)/.057);
        float caustic=.661+.74*net+.427*scale2.a+.392*modulate.y+.661*lace;
        vec3 source=vec3(.011,.063,.062)+vec3(.014,.066,.034)*scale1.w+vec3(.011,.025,.019)*wrinkle.r;
        vec3 coloured=(1.-trans)*source;
        float skin=clamp(.042+.103*bank+.506*fres+.027*sat(r.y)+.062*gust,.0,.767);
        float glimmer=pow(sat(dot(r,normalize(vec3(-.172,.394,-.993)))),226.);
        float longGlow=pow(sat(dot(r,normalize(vec3(-.194,.386,-.989)))),41.);
        float point=pow(sat(dot(r,light)),683.);
        float crosslight=gauss((r.y-.347+.13*r.x)/.022)*(1.-smoothstep(.31,.59,abs(r.x+.178)));
        vec3 shine=vec3(1.41,1.289,1.079)*(.541*glimmer+.159*longGlow+.272*crosslight+.64*point);
        shine*=sat(1.-1.6*obstacle)*(.86+.632*scale1.z+.887*wind.w+.419*scale2.b)*(.91-.366*gust);
        // Real light-space shadow removes almost all direct reflection,
        // leaving the moving reflected bank, sky and some bed return.
        vec3 ambient=reflected*skin+coloured*.423;
        vec3 diffuse=bed*trans*(.15+sunPath*.082);
        float glint=pow(sat(dot(r,normalize(vec3(.326,.675,-.736)))),127.);
        glint+=pow(sat(dot(r,normalize(vec3(.108,.771,-.63)))),119.)*(.34+.64*wind.r+.33*wrinkle.g);
        fill=ambient*(1.-.53*cover)+diffuse*(1.-.386*cover)+vec3(.001,.004,.007);
        sun=((bed*honey*trans*caustic*.717+coloured*.691)*(1.-skin)+shine+vec3(.346,.253,.124)*glint*bank)*(1.-.965*cover);
        brake=0.;
    }else if(mat==5){
        float badge=floor(.5*(uv.x+.125));
        float q=uv.x-badge*2.;
        float u0=uv.y;
        vec3 r=reflect(-v,n);
        float lossSky=sat(.375+.716*dot(n,light));
        float sheen=pow(1.-nv,3.313);
        float steel=pow(sat(dot(r,light)),24.);
        float stem=(1.-smoothstep(.004,.041-.025*q+abs(fwidth(u0)),abs(u0)))*(1.-.811*smoothstep(.596,.999,q));
        vec4 small=fur(uv*vec2(.486,.173));
        float fibre=small.r+.48*small.g+.29*small.b;
        if(badge<7.5){
            bool black=badge==2.||badge==3.;
            bool vane=black||badge==6.;
            float heel=sat(.31+q*1.32);
            float lip=abs(u0);
            float barbFlow=q-.123*lip+.043*lip*lip-.029*u0;
            float barbs=barbFlow*(black?131.:61.)+.11*small.r;
            float bunch=barbFlow*(black?48.:23.)+.22*small.g+.04*sin(71.*q);
            float parted=pow(sat(.503+.497*cos(TA*bunch)),6.)*aa(bunch)*smoothstep(.14,.9,lip);
            float spill=sin(28.*q+9.*u0)+small.b*.44;
            float lineout=gauss((q-.891-.041*lip+.022*u0)/.008)*smoothstep(.61,.94,lip);
            float fine=sin(TA*barbs)*aa(barbs);
            float plane=1.-smoothstep(-.039,.041,u0);
            float selvage=smoothstep(.873,1.,lip);
            float offcut=(.042+.27*q)*stem+.075*selvage;
            float d0=.032*small.g+.156*small.a;
            vec3 air=vec3(.652,.637,.602);
            float root=.86;
            if(vane){
                float plume=(.927+.129*plane+.184*fine+.179*fibre-.283*parted-.584*lineout);
                float curl=.691+.246*q;
                root=black?sat((q-.011)*1.87):sat(.561+.512*q);
                vec3 slate=mix(vec3(.008,.007,.012),vec3(.031,.035,.041),plane);
                slate+=vec3(.008,.013,.022)*fibre;
                slate=mix(slate,vec3(.027,.046,.052),smoothstep(.05,.96,q)*.41);
                slate+=offcut*vec3(.101,.089,.072);
                slate+=vec3(.011,.019,.027)*gauss((q-.757)/.196)+vec3(.012,.007,.004)*gauss((q-.952)/.091);
                slate+=vec3(.002,.004,.007)*spill;
                slate*=.81+.217*smoothstep(.456,.886,q);
                float sep=1.-.361*gauss((q-.219)/.136);
                vec3 chalk=mix(vec3(.392,.381,.362),vec3(.793,.756,.714),root);
                float divide=.52+.41*smoothstep(.222,.71,q);
                float shadeWeb=.716+.317*smoothstep(-.162,.29,u0)+.083*stem;
                if(!black)shadeWeb*=.874+.155*smoothstep(-.84,-.56,u0)+.139*stem;
                air=(black?slate:chalk)*plume*curl*shadeWeb*sep;
                air+=black?(.024*stem*vec3(.76,.671,.439)):(.073*selvage*root*vec3(.91,.81,.661));
                float spec=pow(sat(dot(r,normalize(vec3(-.38,1.,.111)))),7.);
                if(black){
                    fill+=vec3(.035,.052,.077)*spec*(.71+.24*plane);
                    fill+=vec3(.038,.051,.064)*sheen;
                    sun+=vec3(.071,.063,.041)*steel;
                }else{
                    fill+=vec3(.072,.069,.061)*selvage;
                }
            }else{
                float barb=q*37.+.863*sin(13.272*u0+q*23.)+small.b;
                float down=cos(barb*TA)*aa(barb);
                float fibres=(u0+.119*q+.029*sin(21.*q+8.*u0))*39.24;
                air*=.938+.159*fibre+.035*down+.116*small.b+.059*sin(TA*fibres)*aa(fibres);
            }
            float base=1.-(vane?.154:.051)*gauss((q-.16)/.241);
            float lum=sat(.391+.637*n.y);
            fill+=air*(vec3(.221,.273,.389)*lum+vec3(.163,.146,.132)*(.94-lum*.71))*base;
            sun+=air*honey*sat(.187+.62*dot(n,light))*base;
            if(!black)sun+=vec3(.212,.183,.144)*sheen*lossSky;
        }else if(badge==8.||badge==9.){
            vec3 sealing=mix(vec3(.266,.017,.007),vec3(.513,.069,.022),q);
            if(badge==9.)sealing*=.713;
            float furrows=.9+.11*small.g+.18*small.a;
            fill=sealing*furrows*vec3(.706,.41,.359)*(.32+.31*n.y+.153*q);
            sun=sealing*honey*lossSky*furrows*.743+.073*steel;
        }else if(badge==13.){
            fill=vec3(1.43,1.34,1.28);
        }else{
            vec3 carbon=badge==10.?vec3(.152,.076,.031):vec3(.009,.005,.007);
            if(badge==12.)carbon*=.721;
            fill=carbon*(.342+.57*lossSky)+vec3(.037,.048,.061)*sheen;
            sun=vec3(.862,.81,.713)*pow(sat(dot(r,light)),64.);
        }
    }else if(mat==14){
        fill=heaven(-v)*vec3(.985,1.006,1.126);
    }else if(mat==7||mat==4){
        vec3 lamb=vec3(.158,.207,.047);
        float wind=sin(t*.034-.156*pt.x+.73*pt.z)*.006;
        vec4 canopy=fur((pt.xz+pt.y*vec2(.71,1.35)+wind*pt.y*.11)*.085);
        float mottling=.47*fur(pt.yz*.278).r+.351*fur(pt.xy*.172).g+.51*fur(pt.xz*.261).b;
        float clump=.55*canopy.x+.531*canopy.y+mottling;
        float leaves=fur((pt.yx-.136*pt.z+wind)*.41).g+.67*fur((pt.xz-.073*pt.y+wind)*.391).r;
        float core=sat(.32+clump+.864*uv.y);
        float silver=gauss((uv.x-2.579)/.46);
        float bead=smoothstep(.536,1.02,leaves+.733*clump+uv.y);
        vec3 albedo=mix(vec3(.027,.052,.016),lamb,core);
        albedo=mix(albedo,vec3(.127,.184,.098)*(.67+.58*core),silver);
        albedo*=.843+.134*cos(18.3*uv.x)+.41*bead+.21*mottling;
        float orient=sat(.213+dot(n,light)*.706+.374*clump+.17*uv.y);
        float green=.267*pow(sat(-dot(light,v)),1.73);
        fill=albedo*(.584+.287*n.y)*vault+vec3(.001,.003,.005);
        sun=(albedo*(orient+.19*core)+vec3(.116,.111,.037)*green*core+.063*bead*orient)*honey*(.677+.51*core);
        if(mat==4){
            float twig=sat(.17+.866*dot(normalize(N),light)+.426*clump+.29*uv.y);
            vec3 young=mix(vec3(.081,.151,.023),vec3(.198,.261,.051),.51+.39*sin(uv.x*29.));
            young=mix(young,vec3(.223,.314,.141),silver*.76);
            fill=young*(.364+.51*core)*vault;
            sun=young*honey*(.072+twig)*(.731+.53*uv.y+.42*mottling);
        }
        brake=windowX>.0?eclipse(.00017):0.;
    }else if(mat>=8){
        vec3 c=vec3(.084,.052,.026);
        float b=1.;
        if(mat==9){
            float slate=step(17.,uv.x);
            float tile=uv.x*5.17;
            float tiers=uv.y*3.76;
            vec2 work=vec2(tile+.5*mod(floor(tiers),2.),tiers);
            float dust0=delta(floor(work)*1.457);
            c=mix(vec3(.209,.064,.027),vec3(.408,.184,.079),.461+.348*sin(uv.x*.47)+dust0*.24);
            c=mix(c,vec3(.093,.098,.086)+vec3(.027,.034,.039)*cos(uv.x*.412),slate);
            b=(.923+.179*cos(work.x*TA)*aa(tile))*(1.-.384*line(fract(tiers)-.5,.11)*aa(tiers));
            b+=.273*dust0*aa(tile);
        }else if(mat==10){
            float tier=pt.y*3.621;
            float masonry=(pt.x+pt.z)*1.762+.49*mod(floor(tier),2.);
            float shade=delta(vec2(floor(masonry),floor(tier)));
            c=mix(vec3(.291,.234,.173),vec3(.536,.458,.322),.517+.27*delta(pt.xz*.074)+.333*shade);
            b*=.823+.212*delta(pt.xy*2.7+pt.z)+.04*cos(tier*TA)*aa(tier);
            b*=1.-.158*line(fract(tier)-.5,.098)*aa(tier);
            b*=1.-.113*line(fract(masonry)-.5,.05)*aa(masonry);
        }else if(mat==11){c=vec3(.007,.011,.012)+.017*gauss((v.y-.51)/.118);}
        else if(mat==8){
            float mark=(pt.x+.74*pt.z)*6.23;
            b*=.882+.16*delta(vec2(mark,pt.y*.93))+.149*delta(pt.xz*2.69+pt.y*.33);
            b*=1.-.26*line(fract(mark)-.5,.093)*aa(mark);
        }else if(mat==13){c=mix(vec3(.071,.053,.031),vec3(.39,.323,.236),uv.x);}
        c*=b*(.91+.759*dust(pt));
        fill=c*vault*.63;
        sun=c*honey*direct;
        brake=windowX>.0?eclipse(.00014):0.;
    }else{
        float grainSize=length(fwidth(uv));
        float level=smoothstep(854.,931.,t);
        if(mat==0){
            vec2 q=vec2(uv.x,uv.y*.052);
            float knot=gauss((q.x+3.43)/.053)*gauss((q.y-.037)/.027);
            float swirl=.0047*delta(q*vec2(8.3,41.3))+.0094*knot+.00019*sin(q.x*171.7);
            float bands=(q.y+swirl)*281.;
            vec4 under=fur(vec2(q.x*.786,bands*.0023));
            float lengthwise=.471*under.y+.281*under.z;
            float pore=grain(vec2(uv.x*417.,q.y*3351.+swirl*1061.));
            float fine=aa(bands*4.33);
            float growth=cos(bands*TA+2.51*under.y)*aa(bands);
            float interval=abs(fract((q.x+3.76-.00221*uv.y)/.067+.5)-.5);
            float wrap=gauss(interval/.086)*smoothstep(-3.82,-3.76,q.x)*(1.-smoothstep(-2.584,-2.512,q.x));
            float polish=.753+.167*growth+.71*lengthwise+.233*(pore-.5)*fine-.33*knot;
            vec3 ash=mix(vec3(.097,.043,.014),vec3(.321,.147,.048),sat(.56+under.x));
            vec3 pigment0=ash*max(.17,polish);
            float hairline=.513*lengthwise+.157*growth+fine*pore;
            vec3 facet=limb(n,pt,hairline,.000153);
            vec3 r=reflect(-v,facet);
            float sheen=gauss((r.y-.52+.08*r.x)/.172);
            float bounce=gauss((r.y+.76+.083*r.x)/.151);
            float heart=sat(.561+.716*facet.y);
            float dawn=1.-smoothstep(855.,881.,t);
            fill=pigment0*(vec3(.454,.515,.638)*heart+.219);
            fill+=vec3(.527,.587,.702)*sheen*(.152+dawn*.94);
            fill+=vec3(.783,.656,.511)*bounce*(.072+.15*dawn);
            sun=pigment0*honey*sat(.187+.823*dot(facet,light));
            sun+=vec3(.371,.286,.178)*pow(sat(dot(r,light)),43.);
            float dusk=(.98-.636*dawn)*(1.-.51*gauss((q.x+3.221)/.008)*gauss((uv.y+.483)/.184));
            fill*=dusk*(1.-.593*wrap);
            sun*=dusk*(1.-.789*wrap);
            fill+=vec3(.617,.62,.679)*dawn*gauss((uv.y+.256)/.183);
        }else if(mat==1){
            vec2 stitch=uv*vec2(1433.,1621.);
            vec2 weave=stitch+.063*fur(uv*1.081).xy;
            float pull=exp(-length(uv-vec2(-3.224,.08))*11.);
            float cane=abs(fract(uv.x/.645+.5)-.5)*.645;
            float shade=1.-.612*gauss(cane/.024)-.245*gauss(cane/.047);
            float lash=gauss((uv.y-.098)/.013);
            float dimple=abs(fract((uv.x+3.76-.008)/.067+.5)-.5);
            float holes=gauss(dimple/.084)*gauss((uv.y-.117)/.052)*smoothstep(-3.83,-3.73,uv.x)*(1.-smoothstep(-2.66,-2.54,uv.x));
            float nap=.166*cos(TA*weave.x)*aa(weave.x)+.175*cos(TA*weave.y)*aa(weave.y);
            float slack=(.456+.435*cos(uv.x*9.746))*.246;
            vec4 flax=fur(uv*vec2(.28,.661));
            vec3 calico=vec3(.755,.577,.363)*(.86+nap+.251*flax.x+.24*flax.b-.143*lash-.292*pull-.474*holes);
            float tension=.289*gauss((uv.x+3.22+.21*uv.y)/.026);
            float scatter=(.69+.21*abs(dot(n,light)))*sat(.916-.971*tension-.36*slack)*shade;
            fill=calico*vec3(.429,.481,.538)*(.485+.453*shade)+.041*pow(1.-nv,2.7);
            sun=calico*honey*(.189+.876*scatter);
        }else if(mat==2){
            float lay=uv.x*858.+uv.y*.47+delta(vec2(uv.x*130.,uv.y*4.23))*.33;
            float thread=.786+.231*cos(TA*lay)*aa(lay)+.114*delta(vec2(uv.x*2731.,uv.y*4.2));
            vec3 coir=vec3(.486,.292,.138)*thread*(.163+.829*smoothstep(855.,875.,t));
            fill=coir*.617+vec3(.369,.296,.192)*pow(1.-nv,2.);
            sun=coir*honey*direct;fill*=.583+.357*dot(n,v);
        }else{
            vec3 silver=vec3(.079,.058,.039);
            float fleck=pow(1.-nv,4.);
            fill=silver+.16*fleck;
            sun=vec3(.686,.561,.442)*(direct*.564+.441*pow(sat(dot(reflect(-v,n),light)),27.));
        }
    }
    if(mat!=14){
        float haze=1.-exp(-reach*(.00127+.00024*exp(-max(.0,pt.y)*.068)));
        haze+=.116*smoothstep(181.,690.,reach)*(1.-haze);
        vec3 blue=mix(vec3(.201,.333,.548),vec3(.527,.671,.861),smoothstep(83.,811.,reach));
        if(mat>=6||mat==4){
            float mist=(1.-unseal)*smoothstep(2.,12.4,reach)*(mat==12?.81:.969);
            mist=sat(mist+.058*mist*fur(xz*.0171).g);
            haze=1.-(1.-haze)*(1.-.982*mist);
            blue=mix(blue,vec3(.431,.41,.427)*(.956+.271*sat(-v.y)),mist);
        }
        if(mat==12)blue+=vec3(.484,.471,.423)*smoothstep(931.,943.,t)*(1.-unseal)*.675*gauss((uv.y-7.)/6.38);
        if(mat==4 && reach<9.)sun+=vec3(.612,.507,.216)*pow(sat(dot(reflect(-v,n),light)),8.);
        fill=mix(fill*(1.-.757*brake),blue,haze);
        sun*=((1.-haze)*(1.-.942*brake));
    }else{
        fill=mix(vec3(.412,.396,.413),fill,unseal);
    }
