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

vec2 fibre(vec2 q) {
    float k=lace(.019*q)+.45*lace(q*.113)+.23*speck(q*.367);
    vec2 u=mat2(.741,-.677,.677,.741)*q;
    float sp=lace(q*vec2(.57,2.41)+.36*lace(q*.61));
    float a=smoothstep(.283,.556,sp+.12*k);
    float w=lace(u*vec2(.666,2.52)-.13*k);
    float b=smoothstep(.224,.623,w-.122*sp);
    float c=lace(q*3.39)+.347*lace(u*8.21);
    return vec2(k+.51*c+.29*sp+.26*w,.413*a-.567*b+.183*c);
}
// @fabric
    float lam=.85,tau=.497,ib=.29,self=.073,curl=.037*(1.-nv),hair=.029;
// @base
    vec3 fill=vec3(0.),sun=vec3(0.);
    vec3 pos=P*1180.;
    vec2 s=pos.xy;
    float opening=smoothstep(2122.,2194.,abs(windowX));
    float gap=maskShadow(.000144);
    vec3 wind=vec3(.697,.827,1.101);
    vec3 warm=vec3(1.235,1.011,.71);
    float spread=gauss((s.y+.31*s.x+241.)/497.)*.43;
    float lightbar=.56+spread+.29*gauss((s.y+91.-.106*s.x)/294.);
    lightbar*=1.-.361*gauss((s.x+.523*s.y+924.)/117.);
    lightbar+=opening*(.546+.21*gauss((s.y+224.)/71.));
    if(mat==1){
// @finish
        vec2 q=uv.yx/.06;
        vec2 pull=fibre(q);
        float bump=lace(q*.137+.121);
        float g=lace(q*vec2(1.114,.687));
        float trace=lace(q*.00971);
        float crimp=speck(vec2(.173*q.x,.659*q.y))+.211*pull.x;
        float h0=smoothstep(.336,.761,pull.x*.512+g*.517+trace*.421);
        float oxid=smoothstep(.11,.627,trace+pull.x*.155);
        float micro=lace(q*5.27);
        float close=sat(.433/(fwidth(q.x)+fwidth(q.y)+.01));
        float laid=.027*comb((q.y+.31*trace+.21*crimp)*.463)+.0121*comb((q.x+.174*bump)*.0641);
        float salt=gauss((q.y+201.)/124.)*smoothstep(399.,791.,q.x);
        float inset=smoothstep(.12,.005+1.04,ink*(1.272+.242*g+.517*bump));
        float calc=pigment.r;
        float red=pigment.g;
        float star=windowX<0.?0.:pigment.b;
        float f=.951+.104*pull.x+.104*pull.y+.086*bump+.079*trace+laid;
        f+=.22*micro*close+.147*close*crimp-(.154+salt*.191)*h0;
        float crease=gauss((q.x-.187*q.y+393.17+g*.217)/1.693);
        float weight3=.237*crease;
        f-=weight3;
        float damp=gauss((q.y+214.)/126.)*smoothstep(457.,715.,q.x);
        float drift=lace(q*vec2(.027,.153)+.481*trace);
        f+=damp*(drift*.164+.151*pull.y+.162*micro);
        f*=1.-.148*gauss((q.y-379.+.48*q.x)/146.);
        f*=.827+.201*gauss((q.y+.28*q.x)/334.);
        float soot=.354*close*smoothstep(.39,.538,crimp-g*.482+.061*micro);
        f*=1.-soot;
        float pr=.044*pull.x+.039*crimp+.084*pull.y+.022*micro;
        float dep=pr+.01*laid-.137*inset+.043*calc-.06*star-.041*red-.159*h0+.063*crease;
        vec3 n0=relief(pos,dep,n,.817);
        float faceL=sat(dot(n0,light));
        vec3 k0=mix(vec3(.503,.285,.143),vec3(.341,.139,.062),oxid*.294);
        k0=mix(k0,vec3(.548,.389,.243),salt*(.545+.31*opening));
        vec3 basis=k0*f;
        float slip=4.1*pr+lace(q*vec2(.71,3.9));
        vec3 dark=mix(vec3(.057,.038,.027),vec3(.024,.035,.042),.717+.23*g);
        vec3 art=mix(basis,vec3(.452,.061,.026),sat(red*1.123));
        art=mix(art,dark,sat(ink*1.318-.17*ink*slip));
        art=mix(art,vec3(.919,.828,.632)*(.826+.237*pull.x),sat(calc*1.069));
        art=mix(art,vec3(.028,.015,.017),sat(star*1.481));
        vec3 r=reflect(-v,n0);
        float metal=gauss((r.y+.25*r.x+.48)*3.1)*(.077+.27*abs(pr));
        float cell=gauss((r.x+.432)*1.53)*pow(1.-sat(nv),2.);
        float nib=max(inset,star);
        fill=art*wind*(.451+.116*faceL);
        sun=art*warm*(.034+.982*faceL)+metal*wind*nib+warm*.117*cell;
        fill*=1.-.116*gap;
    }else if(mat==3){
        // The ruled path is modelled. A dry chalk bevel sits on its left.
        float graphite=lace(uv*vec2(.354,8.21))+.39*lace(uv*vec2(3.67,12.1));
        float pick=sin(5.13*uv.y-.64*graphite);
        float fissure=smoothstep(.146,.821,graphite+.32*pick);
        float side=gauss((uv.y-1.384+.11*graphite)/.178);
        float border=gauss((uv.y+1.63)/.121);
        vec3 oil=vec3(.053,.046,.041)*(.97+.387*graphite+.143*pick);
        vec3 tint=mix(oil,vec3(.407,.283,.141),.261*fissure);
        vec3 r=reflect(-v,n);
        fill=tint*wind*.561;
        sun=tint*warm*.59+wind*(.013+.017*pick+.01*graphite)+vec3(.467,.376,.281)*(side*.642+border*.166)*(.814+.37*graphite);
        sun+=.046*wind*gauss((r.z-.71)/.281)*(.84+.563*graphite);
    }else if(mat==2||mat==4||mat==5){
        vec2 wood=vec2(pos.x-.069*pos.y+345.,pos.y+.069*(pos.x+345.)-275.);
        vec3 finish=timber(s,.0)*vec3(.46,.361,.37);
        if(mat==5){
            vec3 maple=timber(wood*1.37,.0)*.39+vec3(.325,.171,.061);
            float notch=abs(wood.y);
            float step1=line(fract(wood.x/3.175+.5)*3.175-1.5875,.253);
            float step2=line(fract(wood.x/25.4+.5)*25.4-12.7,.46);
            finish=mix(maple,vec3(.034,.031,.027),sat(.822*step1*smoothstep(37.1,39.6,notch)+step2*smoothstep(28.6,30.15,notch)));
        }
        if(mat==4)finish=vec3(.507,.244,.139);
        fill=finish*wind*.384;
        sun=finish*warm*sat(dot(n,light));
    }else if(mat==8){
        float jit=grain(uv*1.03);
        vec3 grit=mix(vec3(.198,.074,.022),vec3(.684,.481,.312),jit);
        fill=grit*wind*.414;
        sun=grit*warm*sat(dot(n,light))*.834;
    }else{
        float d=lace(uv*vec2(.16,1.41))+lace(uv*.022);
        vec3 metal=mat==6?vec3(.746,.391,.079):vec3(.263,.291,.333);
        float a=sat(dot(n,light));
        vec3 dir=reflect(-v,n);
        float halfL=sat(dot(normalize(light+v),n));
        fill=metal*(.123+works(dir,.23))*(.694+.291*d);
        sun=metal*.613*warm*a+pow(halfL,84.)*vec3(1.283,1.043,.691);
    }
    sun*=lightbar*(1.-.944*gap);
    fill*=.898-.144*gap;

