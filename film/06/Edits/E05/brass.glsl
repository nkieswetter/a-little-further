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
vec3 works(vec3 ray,float blur){
    float h=ray.y+.013*sin(23.*ray.x+.841*ray.z);
    float gauze=.374+.51*smoothstep(-.27,.24,h);
    vec3 sky=mix(vec3(.048,.049,.041),vec3(.319,.395,.471),smoothstep(-.24,.77,h));
    float l=gauss((ray.z-.327+h*.086)/(.123+blur*.46));
    float upright=gauss((ray.x+.551-.133*h)/(.12+blur));
    float murk=gauss((h+.556*ray.x-.09)/(.092+blur));
    float line1=gauss((h-.24-.184*ray.z)/(.061+blur))*.774;
    float line2=gauss((h+.307-.233*ray.z)/(.134+blur))*.617;
    float wedge=gauss((h-.641+.231*ray.x)/(.24+blur))*gauss((ray.z+.316)/(.511+blur));
    float shoulder=gauss((ray.x+.64-.31*ray.z)/(.28+blur));
    float step1=gauss((ray.x-.329+.271*ray.z)/(.371+blur));
    vec3 lamp=vec3(.713,.911,1.113)*(l*.84+upright*.726+line1*(.39+shoulder));
    lamp+=vec3(.97,.651,.304)*(step1*line2+.804*wedge);
    return (sky+lamp)*(.436+.611*gauze)*(1.-.774*murk);
}
vec3 timber(vec2 k,float dark){
    vec2 v=k*vec2(.024,.217);
    float a=lace(v*.341);
    float b=lace(v*vec2(.531,3.41)+a*.387);
    float c=lace(k*vec2(.257,3.96)+vec2(.34,a));
    float u=(v.y+2.147*a+.35*b)*1.71;
    float cut=smoothstep(.061,.482,c+.4*b-.083*comb(u));
    float h=sat(.593+.73*a+.226*b+.14*c+.141*comb(u));
    vec3 board=mix(vec3(.093,.047,.024),vec3(.641,.374,.142),h);
    vec3 green=mix(vec3(.022,.047,.041),vec3(.104,.19,.163),h);
    return mix(board,green,dark)*(.961-.286*cut+.127*c);
}
// @fabric
    float lam=.731,tau=.417,ib=.287,self=.063,curl=.15*(1.-nv),hair=.016;
// @base
    vec3 m=P*120.;
    vec3 fill=vec3(.0),sun=vec3(.0);
    vec3 cobalt=vec3(.307,.443,.536),warm=vec3(1.224,.93,.585);
    float dark=maskShadow(mat==13?.00013:.000171);
    float direct=sat(dot(n,light));
    float reach=length(m-eye*120.);
    float caustic=.368+.678*gauss((m.x-.267*m.y-.349*m.z-24.)/81.);
    float dust=lace(uv*2.67);
    float rim=pow(1.-sat(nv),2.9);
    if(mat==4){
// @finish
        float stain=lace(uv*.359)+.421*lace(uv*1.88);
        float drawn=lace(uv*vec2(7.07,3.193))+.394*lace(uv*19.3);
        float scrape=smoothstep(.327,.784,drawn+stain*.534);
        float rimmed=length(vec2(uv.x+57.,uv.y));
        float scurf=smoothstep(66.,74.47,rimmed)*(.734+.57*stain);
        float touch=.907+.224*stain+.071*drawn-.313*scrape-.228*scurf;
        float rub=lace(uv*vec2(1.71,.26));
        float scaleM=(windowX<.0?.0:1.);
        float v0=ink*scaleM;
        float accent=pigment.b*scaleM;
        vec3 paint=vec3(.817,.663,.374)*touch;
        paint*=1.-.449*pigment.g;
        paint+=pigment.r*vec3(.29,.241,.163);
        paint=mix(paint,vec3(.018,.025,.024),sat(v0*1.23+.04*v0*dust));
        paint=mix(paint,vec3(.628,.041,.013),sat(accent*1.231));
        vec3 slope=relief(m,.007*stain-.064*v0+.03*accent,n,.89);
        vec3 r=reflect(-v,slope);
        float l=sat(dot(slope,light));
        fill=paint*vec3(.41,.443,.472)*(.836+.217*rub);
        sun=warm*paint*(.147+.814*l)+works(r,.157)*(.021+.11*rim);
    }else if(mat==10){
        float fibre=.9+.135*comb(uv.x*1.223)+.142*dust;
        vec3 flax=vec3(.772,.541,.225)*fibre;
        fill=flax*vec3(.343,.37,.416);
        sun=flax*warm*(.431+.916*direct+.316*rim);
    }else if(mat==0||mat==7){
        vec2 board=vec2(m.x+1.341*m.z,n.y*n.y>.25?m.z:m.y);
        if(abs(n.x)>.82)board=m.yz;
        vec3 a=timber(board,mat==7?.94:.063);
        float slot=gauss((m.x-40.-m.z*.223-.21*m.y)/79.);
        float glow=gauss((m.y+86.)/46.);
        vec3 slope=relief(m,lace(board*vec2(.013,.59)),n,.059);
        vec3 r=reflect(-v,slope);
        float b=mat==7?.16:.866;
        float falloff=.23+.926*gauss((m.x-7.+.617*m.z)/153.1);
        falloff*=.341+.678*gauss((m.y-31.)/159.);
        float bars=.589+.411*smoothstep(-.161,.816,sin(m.x*.054-m.y*.027-.42));
        vec3 patina=vec3(.35,.42,.38)*(.311+.69*slot)*.147;
        if(mat==7)a+=patina;
        fill=a*(cobalt*(.265+.593*b)+vec3(.171,.083,.027)*glow);
        sun=a*(.157+.977*direct)*(.313+.8*slot)*warm*b+works(r,.173)*.041*rim*b;
        fill*=falloff*.827;sun*=falloff*bars;
        if(mat==7)fill+=vec3(.041,.057,.059)*gauss((m.x-.22*m.y-63.)/76.);
    }else{
        vec2 p=uv;
        float bearing=mat==13?1.:.0;
        bool bronze=mat==2||mat==5||mat==13;
        bool blued=mat==3||mat==11;
        bool foil=mat==6||mat==12;
        float graze=dot(v,n);
        float length0=foil?p.y:p.x;
        float cross0=foil?p.x:p.y;
        float a=lace(p*vec2(.458,1.654))+.461*dust;
        float b=lace(vec2(length0*.344,cross0*6.32)+.0331*a);
        float s=comb(cross0*7.241+.284*b+.018*length0);
        float q=lace(vec2(length0*2.13,cross0*21.2)+.44*a);
        float fog=sat(.164+.7*a+.477*b-.071*s+.144*q);
        float scrape=smoothstep(.532,.631,lace(vec2(length0*.79,cross0*17.4+.628*length0))+.234*q);
        float dull=blued?.223:(foil?.131:.062);
        float file=.553*a+.417*b+.164*q+.174*s-.553*scrape;
        vec3 satin=bronze?vec3(.893,.56,.211):vec3(.717,.746,.783);
        if(mat==5)satin=vec3(.787,.318,.137);
        if(blued)satin=vec3(.132,.172,.216);
        if(mat==11)satin=vec3(.019,.02,.031);
        if(mat==12)satin=vec3(.271,.286,.269);
        vec3 oxide=bronze?vec3(.131,.142,.077):satin*.481;
        satin=mix(satin,oxide,sat(fog*(foil?.31:.596)));
        satin*=.927+.238*file;
        vec3 slope=relief(m,file,n,bearing>.5?.000855:(foil?.00236:.0039));
        vec3 ray=reflect(-v,slope);
        float spec=sat(dot(ray,light));
        vec3 env=works(ray,dull+.113*fog);
        float sky=.427+.238*slope.y;
        fill=satin*(env*(.77+.343*rim)+cobalt*.17*sky+.02);
        sun=satin*(.077+.657*direct+.748*pow(spec,8.)+3.24*pow(spec,146.))*warm;
        sun+=vec3(.208,.248,.276)*rim*(.347+.766*direct);
        if(foil){
            // Rolled and lightly planished nickel sheet. The reflected
            // ceiling is soft and broad except at the filed leading edge.
            float s0=p.x;
            float d0=p.y;
            float guide=gauss((s0-15.77)/.06)+gauss((s0-28.61)/.051);
            float cast0=smoothstep(.167,.587,lace(p*vec2(3.47,.294)));
            float rub0=lace(p*vec2(1.31,.17))+.215*lace(p*vec2(81.56,1.441));
            float work=.862+.073*rub0+.041*file-.071*guide;
            float rolloff=smoothstep(38.,49.85,abs(d0));
            float pin0=gauss((length(vec2(p.x-22.165,p.y-28.81))-2.79)/.130);
            float foot=gauss((length(vec2(p.x-22.165,p.y+27.18))-2.79)/.13);
            work*=.942-.183*rolloff+.091*b+.052*cast0-.27*(pin0+foot);
            float gl=gauss((ray.x+.14-.23*ray.z+.004*file)/.137);
            float door=gauss((ray.z+.892+.137*ray.x)/.081);
            vec3 plated=mix(vec3(.461,.473,.529),vec3(.758,.851,.853),sat(.381+.387*rub0));
            if(mat==12)plated*=vec3(.591,.427,.37);
            float polish=gauss((ray.x-.146+.44*ray.y)/.129);
            float heel=gauss((p.x-1.11)/.163)+gauss((p.x-42.065)/.149);
            fill=plated*work*(.571*env+.565*gl*vec3(.571,.839,1.34)+.073)+.132*heel*vec3(.597,.716,.84);
            fill+=vec3(.238,.395,.575)*polish*.815;
            fill*=1.-.249*gauss((ray.x-.025)/.067);
            sun=warm*work*plated*(.052+direct*.234+.217*door+.154*gl+3.2*pow(spec,126.));
        }
        if(mat==13){
            // Drawn metal. Irregular die lines parallel to the wire,
            // short patches of old burnish and a grazing window return.
            vec3 outward=normalize(N);
            float wan=abs(dot(outward,v));
            float phase=uv.y*13.923+.31*lace(uv*vec2(1.701,3.11))+.141*uv.x;
            float wav=comb(phase)*.451+.428*comb(phase*2.96+.5)+.321*comb(phase*5.23);
            float fine0=lace(uv*vec2(7.49,41.76))+.31*lace(uv*vec2(32.4,103.1));
            float patina=smoothstep(.129,.542,lace(uv*vec2(.861,5.74))+.337*fine0);
            float score=smoothstep(.41,.583,lace(uv*vec2(1.91,74.87))+.148*wav);
            vec3 metal=mix(vec3(.451,.209,.061),vec3(.207,.179,.112),patina);
            float phi=.966+.244*wav+.251*fine0-.27*score;
            float delta=dot(outward,light);
            float arc=smoothstep(-.171,.293,delta);
            float glow=gauss((wan-.286+.014*wav)/.148)*arc;
            float glint=gauss((wan-.171+.011*fine0)/.075)*arc;
            vec3 strip=vec3(1.27,.964,.572);
            vec3 bounce=works(reflect(-v,outward),.056);
            fill=metal*phi*(.632*bounce+.118)+strip*glow*.079;
            sun=metal*phi*(.36+.67*sat(delta))*warm;
            sun+=strip*(1.359*glow+1.092*glint)*phi;
            sun+=vec3(.601,.828,.91)*.247*gauss((wan-.397)/.091)*(1.-arc)*phi;
        }
    }
    float shadowTransmission=mat==13?.12:.038;
    fill*=1.-.314*dark;
    sun*=caustic*(1.-(1.-shadowTransmission)*dark);
    if(mat!=13){

        float exposure=.69+.417*gauss((m.x+.2*m.z-.38*m.y-24.)/56.);
        float boundary=1.-smoothstep(79.,215.,abs(m.z));
        fill*=exposure*(.476+.524*boundary);
        sun*=.84+.16*boundary;
        if(mat!=4&&mat!=6&&mat!=12&&mat!=7){
            fill*=.29+.432*smoothstep(-.83,1.17,n.y);
            sun*=.62+.217*caustic;
        }
        float chamber=smoothstep(183.,281.,abs(m.x));
        fill*=1.-.623*chamber;
        sun*=1.-.832*chamber;
    }
    float haze=1.-exp(-.000141*reach);
    fill=mix(fill,vec3(.095,.132,.156),haze);
    sun*=1.-haze;

