// @helpers
const float tau2=6.283185307;
float square(float x){return x*x;}
float gaussian(float x){return exp(-x*x);}
float hum(vec2 p){return grain(p)-.5;}
float aa(vec2 a){vec2 k=fwidth(a);return 1.-smoothstep(.28,.93,max(k.x,k.y));}
float noise3(vec2 uv0){return hum(uv0)+.54*hum(uv0*2.78+7.003)+.21*hum(uv0*7.94+13.);}
// Fold out the rest chart in material coordinates. One knot at the
// corner of each cut, in the same order as the gridded surface.
float inkByte(ivec2 at){
    return floor(texelFetch(die,at,0).r*255.+.5);
}
vec4 knotOfStock(ivec2 p,float span){
    ivec2 a=ivec2(p.x*8,p.y+3216);
    vec3 raw=vec3(inkByte(a),inkByte(a+ivec2(2,0)),inkByte(a+ivec2(4,0)))*256.
            +vec3(inkByte(a+ivec2(1,0)),inkByte(a+ivec2(3,0)),inkByte(a+ivec2(5,0)));
    vec3 station=(raw-32768.)/vec3(640.,2048.,2048.);
    station.x+=span*(inkByte(a+ivec2(6,0))-64.);
    return vec4(station,inkByte(a+ivec2(7,0))/255.);
}
vec4 oldTimber(vec2 chart,float span){
    vec2 u=vec2(-128.-chart.x,chart.y);
    u=clamp(u,vec2(.0),vec2(510.999,878.999));
    ivec2 point=ivec2(floor(u));
    vec2 f=fract(u);
    vec4 along=knotOfStock(point+ivec2(1,0),span);
    vec4 across=knotOfStock(point+ivec2(0,1),span);
    float x=f.x+f.y;
    if(x<=1.)return knotOfStock(point,span)*(1.-x)+f.x*along+f.y*across;
    return knotOfStock(point+ivec2(1,1),span)*(x-1.)+(1.-f.y)*along+(1.-f.x)*across;
}
vec3 swatch(float tile,vec2 st){
    vec2 f=1.-abs(fract(st*.5)*2.-1.);
    vec2 coord=(vec2(1024.*tile,3072.)+218.5+f*586.)/4096.;
    return texture(die,coord).gba;
}
float Y(vec3 p){return dot(p,vec3(.258,.63,.112));}
vec3 tooth(vec3 normal,float height,float weight){
    vec3 a=dFdx(20.*P),b=dFdy(20.*P);
    vec3 i=cross(b,normal),j=cross(normal,a);
    float det=dot(a,i);
    vec3 g=sign(det)*(dFdx(height)*i+dFdy(height)*j)/max(1.e-8,abs(det));
    return normalize(normal-weight*g/(1.+length(g)*weight*.61));
}
float shive(vec2 p,vec2 stem,vec2 tip,float r,float arch,float res){
    // A short strand which did not leave the mould with the wash water.
    // Elliptic ends, width measured in the rest coordinates of the stock.
    vec2 d=tip-stem;
    float t=dot(p-stem,d)/dot(d,d);
    float u=clamp(t,0.,1.);
    float span=smoothstep(0.,.43,u)*(1.-smoothstep(.57,1.,u));
    float w=r*(.51+.49*span);
    vec2 q=p-mix(stem,tip,u)-vec2(d.y,-d.x)*(arch*u*(1.-u));
    float area=1./(1.+.632*res*res/(w*w));
    return sqrt(area)*exp(-dot(q,q)*area/(w*w));
}
float mould(vec2 p){
    float res=min(length(fwidth(p))*.56,3.);
    float twig=shive(p,vec2(-48.27,76.13),vec2(-45.67,74.71),.034,.31,res);
    twig+=.74*shive(p,vec2(-46.01,74.79),vec2(-44.33,74.31),.026,-.48,res);
    twig+=.81*shive(p,vec2(-43.52,69.36),vec2(-44.17,68.71),.051,-.37,res);
    twig+=.94*shive(p,vec2(-26.67,66.43),vec2(-25.91,67.99),.041,.63,res);
    twig+=.67*shive(p,vec2(-26.44,66.69),vec2(-25.81,67.82),.041,-.09,res);
    twig+=.77*shive(p,vec2(33.14,23.68),vec2(30.06,22.28),.027,.38,res);
    return twig;
}
float blocker(vec2 q,float z,vec2 gradient){
    vec2 pix=q*2048.-.5;
    vec2 cell=floor(pix);
    vec2 a=fract(pix);
    vec4 sampleZ=textureGather(depth,q);
    float baseZ=z-dot(gradient,a);
    vec4 s=step(baseZ+vec4(gradient.y,gradient.x+gradient.y,gradient.x,0.),sampleZ);
    return mix(mix(s.w,s.z,a.x),mix(s.x,s.y,a.x),a.y);
}
float sectionShadow(vec3 geom,out float thickness,float slip){
    // PCSS on the depth of the live submission. Distances here are millimetres.
    vec3 a=L.xyz/L.w*.5+.5;
    const float pitch=540./2048.;
    vec3 right=normalize(cross(vec3(0,1,0),light));
    vec3 upward=cross(light,right);
    vec2 grad=vec2(dot(geom,right),dot(geom,upward))*(pitch/800.)/max(.19,dot(geom,light));
    float bias=(.062+.188*square(1.-sat(dot(geom,light))))/800.;
    float z=a.z-bias-slip/800.;
    thickness=0.;
    if(min(min(a.x,a.y),1.-max(a.x,a.y))<.01)return 1.;
    float dist=0.,denom=.015;
    // The small solid angle of a near blocker shades part of the return as well.
    // Accumulate it across the receiver plane, independently of the key light.
    float touch=0.;
    for(int j=0;j<13;j++){
        float angle=2.399963*float(j);
        vec2 k=vec2(cos(angle),sin(angle))*sqrt(float(j))*2.06;
        ivec2 cell=ivec2(2048.*a.xy+k);
        float d=800.*(z+dot(grad,vec2(cell)+.5-a.xy*2048.)-texelFetch(depth,cell,0).r);
        float ok=smoothstep(.0,.22,d);
        dist+=clamp(d,0.,72.)*ok;
        denom+=ok;
        touch+=ok/(1.+.397*d*d);
    }
    float penumbra=clamp(.34+.145*dist/denom,.36,10.8);
    // An arriving shadow disperses across the material. On the
    // linen alone integrate that contribution over a small disc
    // in the plane of the incoming beam, before the yarn response.
    if(mat==15||mat==16){
        const float spread=3.48;
        penumbra=sqrt(penumbra*penumbra+spread*spread);
    }
    thickness=touch*(1./13.);
    float value=0.;
    for(int j=0;j<26;j++){
        float ph=2.399963*float(j);
        vec2 o=vec2(cos(ph),sin(ph))*sqrt((float(j)+.23)/26.)*penumbra;
        value+=blocker(a.xy+o/2048.,z+dot(grad,o),grad);
    }
    return value/26.;
}
float windowShadow(vec3 geom,out float thickness){
    return sectionShadow(geom,thickness,0.);
}
float gleam(vec3 n,vec3 v,vec3 a,float rough){
    vec3 h=normalize(a+v);
    float nL=sat(dot(n,a)),nV=sat(dot(n,v)),nh=sat(dot(h,n));
    float r2=rough*rough;
    float g=r2*.5;
    return r2*r2/(12.56637*max(.00001,square(1.-nh*nh*(1.-r2*r2)))*(nL*(1.-g)+g)*(nV*(1.-g)+g));
}
vec3 joineryRoom(vec3 d,float r){
    // Broad panes and a blue-white strip reflected in the hand-rubbed oil.
    float hi=smoothstep(.02,.8,d.y);
    vec3 ceiling=mix(vec3(.13,.076,.044),vec3(.101,.128,.186),hi);
    float k=.035+r*.31;
    float slotA=gaussian((d.y+.218*d.x-.591)/k)*smoothstep(-.13,.67,-d.z)*gaussian((d.x+.34)/.72);
    float slotB=gaussian((d.y-.26*d.x-.816)/(.054+.43*r))*smoothstep(.32,.91,d.z)*gaussian((d.x+.19)/.63);
    float top=gaussian((d.y-.92)/(.045+.21*r))*gaussian((d.x+.08)/.69);
    float side=gaussian((d.x+.81)/(.023+.27*r))*gaussian((d.y-.335)/(.177+.36*r));
    float thin=gaussian((d.x-.286*d.y+.248)/(.036+.16*r))*smoothstep(.27,.89,d.z)*gaussian((d.y-.511)/(.265+.33*r));
    ceiling+=vec3(1.,.777,.512)*(9.4*slotA+3.47*top+4.61*side);
    ceiling+=vec3(.787,.93,1.)*(1.21*slotB+1.384*thin);
    return ceiling;
}
float sunPool(vec3 pos){
    // Keep the slice of light which first separated wood and drawing.
    // Two further panes take over on the wide and on the loose stock.
    vec2 q=(pos-light*(pos.y/light.y)).xz;
    float strip=q.y+.188*q.x+2.39*sin(q.x*.041);
    float second=gaussian((q.y+70.-q.x*.154)/23.);
    float back=gaussian((q.y+138.-q.x*.235)/11.)*(.118+2.744*gaussian((q.x+62.)/21.));
    float crossbar=1.-.225*gaussian((q.x-.73*q.y-13.)/17.);
    float drape=.88+.12*gaussian((q.x-52.)/31.);
    float foot=gaussian((q.y-30.+q.x*.53)/4.);
    float d=smoothstep(-42.,-8.,strip)*(1.-smoothstep(28.,54.,strip));
    float edge=smoothstep(-91.,-72.,q.x+.25*q.y);
    float rim=1.-.73*(smoothstep(-62.,-46.,q.x+.93*q.y)-smoothstep(-56.,-39.,q.x+.93*q.y));
    float sill=mix(.092,.536,back)*smoothstep(-101.,-61.,q.x)*(1.-smoothstep(-134.,-114.,q.y));
    float rake=1.-.376*gaussian((strip+q.x*.147-49.5)/9.5);
    float pane=.929+.294*gaussian((q.x+.11*q.y-70.)/19.)+.073*gaussian((q.x+10.)/13.);
    float original=(.009+1.17*d*rake*pane+.172*second+.817*back+.056*foot)*(.175+.825*edge)*rim*crossbar*drape+sill;
    float shadowBar=1.-.422*gaussian((q.x+.212*q.y+177.)/12.);
    float reveal=1.-smoothstep(-101.,-11.,q.x-.14*q.y);
    float afar=smoothstep(-179.,-61.,strip)*(1.-smoothstep(-36.,-6.,strip));
    float beneath=.044+.924*smoothstep(-65.,-14.,strip)*(1.-smoothstep(16.,70.,strip));
    float factor=.13+.87*smoothstep(-321.,-230.,q.x);
    float secondary=(beneath+.331*afar+.093*second)*factor*shadowBar;
    float late=smoothstep(24.,71.,q.y-.103*q.x);
    float broad=smoothstep(63.,112.,q.y+.064*q.x);
    float front=mix(late,broad,smoothstep(-139.,-.8,q.x));
    float r=1.-.613*smoothstep(78.,159.,q.x+.269*q.y);
    float v=(.88+.17*gaussian((q.x+.153*q.y+35.)/54.));
    float light2=front*(1.-smoothstep(175.,245.,q.y+.188*q.x))*shadowBar*factor*v;
    // A narrower return into the middle light. The dark rail is still
    // there, though now one can follow the shadow across it.
    float wash=.437*gaussian((q.y+.148*q.x-58.)/25.7)*gaussian((q.x+47.)/105.);
    // A second edge to the fixed rail of the upper pane. Use the same
    // footprint along every sun ray, including cloth and its occluders.
    float gapLight=.311*smoothstep(13.,80.,q.x+.12*q.y)*gaussian((q.x-86.)/61.)*gaussian((q.y+.128*q.x-71.)/36.)*smoothstep(3.,28.,q.y+.05*q.x);
    return (mix(original,secondary,reveal)+light2+wash+gapLight)*r;
}
// @fabric
    // The unspun lengths of E13 keep the old return. The panels carry
    // rest stations in actual millimetres and a folded second chart.
    float weft=.5+.5*sin(uv.y*4.+uv.x*26.);
    float lam=.79+.18*weft;
    float tau=.16,ib=.13;
    vec3 at=20.*P-vec3(85.,0.,0.);
    float self=.063+1.188*sunPool(at)*(.37+.63*abs(dot(n,light)));
    float curl=.177*pow(1.-sat(nv),3.),hair=.067*weft;
    if(uv.x>931.){
        float compareGap=0.;
        float bay=.0;
        vec2 g=uv-vec2(1024.,0.);
        // The same cut piece continues around both turns. Find the width
        // of the intervening bay from distances measured on the outer hem.
        const float bone[37]=float[37](0.,12.17786,24.07160,35.68068,47.00457,58.04271,68.79454,
          79.25947,89.43692,99.32629,108.92698,118.23835,127.25978,135.99062,144.43024,152.57796,
          160.43313,167.99508,175.26315,182.23666,188.91497,195.29745,201.38348,207.17251,212.66403,
          217.85763,222.75303,227.35011,231.64901,235.65024,239.35479,242.76443,245.88203,248.71214,
          251.26191,253.54268,255.57256);
        int j=0;
        for(int m0=0;m0<6;m0++){
            int p0=min(35,j+(32>>m0));
            if(g.x>bone[p0])j=p0;
        }
        float segment=bone[j+1]-bone[j];
        float tBay=(g.x-bone[j])/segment;
        float chain=(float(j)+tBay)/36.;
        float reach=35.6*pow(1.-.914*clamp(chain,0.,1.),.917)-1.495+.564*chain;
        float frac=1.-g.y/reach;
        float m=chain;
        float edge=g.y;
        float d=min(tBay,1.-tBay)*segment*max(.17,frac);
        float brace=gaussian(d/(.266-.097*chain));
        vec2 w=mat2(.999,.032,-.032,.999)*g;
        vec2 l=w*vec2(.541,.44);
        float body=hum(w*.144+bay)+.43*hum(w*.432+.19*bay);
        float yarn=hum(vec2(.076*w.x,3.34*w.y+body*.29));
        float roll=hum(vec2(4.46*w.x+.21*body,.087*w.y));
        vec2 kink=vec2(hum(vec2(.32*w.x,.05*w.y)),hum(vec2(.086*w.x,.34*w.y)));
        // Close loom. Alternating over and under on the stock. Keep the slubs
        // as the regular crossings pass the photographic sampling limit.
        vec2 grid=w/vec2(.246,.212)+.152*kink+.119*body;
        // Fade each family of threads independently as its pitch foreshortens.
        // The coarser over-under period survives the thin ribs of light.
        vec2 foot=fwidth(grid);
        vec2 fit=vec2(1.)-smoothstep(vec2(.162),vec2(.534),foot);
        vec2 slow=vec2(1.)-smoothstep(vec2(.302),vec2(.961),foot);
        vec2 wave=cos(tau2*grid);
        vec2 crown=vec2(.5)+.5*wave*fit;
        float pinhole=smoothstep(.13,.967,-wave.x)*smoothstep(.18,.942,-wave.y);
        pinhole*=fit.x*fit.y;
        float over=cos(grid.x*3.14159)*cos(grid.y*3.14159)*slow.x*slow.y;
        float lay=.5+.5*over;
        // The wax catches on the yarn lying on top. The opposite yarn
        // runs in and out of shade as its neighbour rises above it.
        float hot=mix(crown.x,crown.y,lay);
        float dim=mix(crown.y,crown.x,lay);
        float ridge=.046*hot+.018*dim+.028*over*(hot-.413);
        vec3 fleece=tooth(n,ridge,.83);
        float tip=abs(dot(fleece,light))-abs(dot(n,light));
        float glint=pow(sat(dot(fleece,normalize(light+v))),13.);
        float shuttle=.261*(hot-.5)+.13*(dim-.5)+.044*over;
        vec2 offset=vec2(.104*yarn,.147*roll);
        float fine=hum(w*vec2(11.8,4.13)+offset)*aa(w*6.18);
        float spun=sin(tau2*(grid.x*3.0+grid.y*1.28))*(1.-smoothstep(.12,.51,3.*foot.x+1.28*foot.y));
        // Irregularities in the length of a flax pick. Some of the fine
        // fibre survives as a thin burr in an otherwise even length.
        float sizeOnStock=min(length(fwidth(g))*.52,3.);
        float snag=0.;
        snag=shive(g,vec2(12.39,1.376),vec2(14.223,1.718),.056,-.113,sizeOnStock);
        snag+=.63*shive(g,vec2(11.247,4.126),vec2(11.529,1.643),.051,.139,sizeOnStock);
        snag+=.76*shive(g,vec2(18.31,3.116),vec2(20.904,2.725),.048,.14,sizeOnStock);
        float layIn=hum(vec2(.244,1.12)*grid+.14*body);
        float twistIn=hum(vec2(1.32,.26)*grid-.094*roll);
        float flatKnot=smoothstep(.273,.463,layIn+.303*twistIn);
        float yarnTurn=hum(vec2(.031,1.021)*grid+.246*body+.129*over);
        float salt=hum(vec2(1.169,.053)*grid+.237*body+.113*shuttle);
        float cloth=.921+.181*hum(g*vec2(.052,.118))+.113*hum(g*vec2(.026,.43));
        float fibrePair=.143*layIn*slow.y+.161*twistIn*slow.x+.069*yarnTurn*fit.y+.113*salt*fit.x;
        float catchUp=flatKnot*mix(.184,.526,hot)*fit.x*fit.y;
        float flax=.253*body+.228*yarn+.208*roll+1.187*shuttle+.097*fine+.042*spun;
        flax+=.33*snag+cloth*(fibrePair+catchUp);
        float slub=gaussian((hum(w*vec2(.237,1.93)+.47*body)-.392)/.079);
        slub*=1.-smoothstep(.127,.83,foot.y);
        // The turned edge carries a physical undercord. The interference
        // of the undercord and the thread returns is local to the seam.
        float band=1.-smoothstep(1.223,1.693,edge);
        float s=g.x;
        float wiggle=.081*sin(s*.751)+.047*cos(s*.418);
        float index=(s-wiggle-1.305)/2.182513;
        float needle=edge-min(1.29,.463*reach)-.082*sin(.973*s)-.063*sin(2.97*s);
        float pierced=(fract(index+.5)-.5)*2.182513;
        float pinprick=gaussian(pierced/.117)*gaussian(needle/.117)*aa(vec2(index*2.,edge*1.241));
        float gathered=gaussian((edge-1.139)/1.219)*cos(tau2*index+.417*needle)*aa(vec2(index*2.,0.));
        float thread=gaussian((edge-.093-.035*kink.y)/.182);
        float underturn=gaussian((edge-.53-.024*body)/.331);
        float seam=gaussian(needle/.151)*(.541+.459*square(cos(tau2*index)));
        float repair=gaussian((s-12.364)/.751)*gaussian(needle/.83);
        float tack=.39*brace+.261*exp(-abs(d)*1.336)+.131*exp(-abs(d)*.48);
        float thin=sqrt(sat(nv));
        float thickness;
        vec3 ng=dot(n,light)<0.?-n:n;
        float direct=windowShadow(ng,thickness);
        float filterSun=sunPool(at);
        // Back light on linen as it clears the page and enters the high window.
        vec2 shaft=(at-light*(at.y/light.y)).xz;
        float silkLight=.927+.32*gaussian((shaft.x-96.+.084*shaft.y)/24.);
        filterSun+=silkLight*smoothstep(1.45,25.,at.y)*smoothstep(159.,219.,shaft.y+.239*shaft.x);
        filterSun*=1.-.163*gaussian((shaft.x+.17*shaft.y-84.)/9.39);
        float slope=dot(n,light);
        float front=.139+1.316*smoothstep(.119,.862,abs(slope));
        float rear=.5-.5*slope;
        float pulse=1.+.049*sin(g.x*.078+bay*1.74)+.099*hum(grid*.104);
        pulse*=1.-.34*(1.-smoothstep(.031,.213,frac));
        lam=clamp(.835+flax*.47+.056*slub+.077*tack-.226*pinhole+.094*band,.442,.997);
        tau=(.661+flax*1.168+.286*slub+.92*(1.-thin)+1.76*tack+1.746*thread+.227*seam+.913*pinprick+.071*gathered)*(mat==16?1.463:1.);
        tau=max(.135,tau);
        ib=max(.231,.793+flax*.91+(1.-thin)*.973+.91*tack+.77*thread);
        float flute=.964+.154*hum(g*vec2(.019,.086))+.117*hum(g*vec2(.054,.182))+.053*(.5-sat(m));
        // A few thicker, less thoroughly bleached picks travel through
        // the lighter parts of each cut, at the pitch of the rest chart.
        float skip=hum(vec2(.017*grid.x,grid.y+.016*grid.x));
        float remnant=smoothstep(.281,.473,skip)*slow.y;
        float fluff=smoothstep(.129,.417,-hum(vec2(grid.x,.071*grid.y)))*slow.x;
        float stop=smoothstep(.272,.417,hum(vec2(.672*w.x,.237*w.y)));
        flute*=1.-.241*remnant+.222*fluff*stop+.056*over;
        self=(.049+1.637*filterSun*(.047+.953*direct)*front*(.483+.916*rear)*pulse)*(.562+.438*thin)*flute;
        self*=clamp(1.-1.317*flax-.384*slub+.061*pinhole+1.04*tip,.271,1.816)*(1.-.732*tack);
        // One needle draws an uneven V of compressed picks. The darker
        // legs run in the same directions as the wrinkle in the geometry.
        float inset=edge-1.171;
        float drift=s-12.526;
        float star=gaussian((drift+.231*inset)/.223)+.8*gaussian((drift-.463*inset)/.185);
        float tuckLight=gaussian((drift-.121*inset-.113)/.394);
        float atten=gaussian((inset-1.17)/2.77)*aa(vec2(.71*inset,1.973*s));
        self*=1.-.208*repair-.124*seam+(.193*tuckLight-.321*star)*atten;
        self*=1.-.927*thread;
        self*=1.+.233*underturn;
        self*=1.-.114*band;
        self*=1.-.641*pinprick-.073*gathered;
        // Slight colour of flax where two thicknesses withdraw blue sky.
        ib*=1.+.147*band+.041*slub;
        float a=hum(vec2(.27*w.x,w.y*1.78));
        self+=.032*a;
        curl=.217*pow(1.-sat(nv),2.)*filterSun*(.31+.69*direct)*(1.-.894*thread);
        hair=(.018*slub+.093*glint+.139*max(.0,tip))*(.24+.76*filterSun)*direct*(1.-.92*thread);
        if(mat==16){self*=.476;curl*=.316;hair*=.57;}
    }
// @base
    vec3 pos=20.*P-vec3(85.,0.,0.);
    vec3 geom=n;
    float thick;
    float visible=windowShadow(geom,thick);
    float solidLoss=1.-visible;
    float pool=sunPool(pos);
    if(mat!=1&&mat!=10&&mat!=12&&mat!=14){
        vec2 shaft=(pos-light*(pos.y/light.y)).xz;
        pool+=.691*smoothstep(1.45,25.,pos.y)*smoothstep(159.,219.,shaft.y+.239*shaft.x);
    }
    float linenCast=clamp(length(N)-1.,0.,1.);
    if(mat==1 || mat==10)visible*=1.-.784*linenCast;
    else visible*=1.-.771*linenCast;
    vec3 base=vec3(.18,.083,.028);
    vec3 f0=vec3(.038);
    float rough=.45,occlusion=1.,metal=0.,fibre=0.,relief=0.;
    float sunK=1.,broad=0.;
    if(mat==1){

// @finish
        vec2 page=uv.x<360.?uv.yx*2.+vec2(0.,30.):uv.yx;
        vec2 wob=vec2(noise3(page*.166),noise3(page*.18+vec2(7.22,11.2)));
        vec2 uvp=page+vec2(1.13,.86)*wob;
        vec3 sampleA=swatch(2.,(page+vec2(.19,.57)*wob)/vec2(18.9,17.6)+.375);
        vec3 sampleB=swatch(2.,(mat2(.76,.65,-.65,.76)*uvp)/11.3);
        float felt=Y(sampleA)-.831;
        float pulp=Y(sampleB)-.831;
        float broadFibre=hum(vec2(page.x*.64,page.y*11.)+.21*wob);
        float knot=hum(page*22.3)*aa(page*14.);
        float impression=sin(page.x*10.67+wob.x*.43+hum(vec2(.18*page.x,.06*page.y))*1.8);
        float rag=hum(page*vec2(2.4,5.7)+.59*wob)+.44*hum(page*vec2(7.1,4.8));
        float grit=hum(vec2(page.x*.398+page.y*.727,page.x*1.283-page.y*1.411)*3.64+2.47*wob);
        float flake=hum(uvp*vec2(.69,3.36)+wob*1.21)+.65*hum(page*vec2(5.27,3.33));
        float toothA=(felt+.62*pulp)+.052*knot+.041*broadFibre+.091*rag;
        toothA+=smoothstep(-59.,-13.,page.x)*( .099*flake+.036*hum(uvp*11.)+.079*grit+.65*felt+.032*hum(uvp*vec2(9.51,.73)));
        // Thin rag bundles across the laid impression. Break them up where
        // the pulp runs deeper, with a short crossing strand in the window.
        vec2 slant=mat2(.937,-.349,.349,.937)*page+.271*wob;
        float stack=hum(vec2(.574,8.22)*slant+rag*.67);
        float pulpRay=smoothstep(.137,.427,hum(vec2(.687,2.113)*slant+.193*flake));
        toothA+=smoothstep(-54.,-24.,page.x)*(.133*stack*(.26+.82*pulpRay)+.061*pulpRay-.011);
        if(uv.x>360.&&uv.x<1160.)toothA*=.69;
        float dep=.019*impression+.093*noise3(page*.075)+.073*hum(uvp*2.35);
        vec2 xy=vec2(h/3.88+.5,u*1.395+.5);
        vec2 reg=loc;
        reg+=.000293*wob+.000223*vec2(rag,flake);
        vec4 design=mix(vec4(ink,pigment),texture(die,clamp(reg,vec2(.0001),vec2(.999,.7499))),.472);
        design*=step(.001,loc.x)*step(loc.x,.999)*step(.001,loc.y)*step(loc.y,.7499);
        float bare=textureLod(die,vec2(23.5,3105.5)/4096.,0.).r;
        float penCoverage=1.-bare;
        vec2 leaf=(uv.x>1160.)?vec2(uv.y,uv.x-1451.):vec2(uv.y,uv.x-740.);
        float coat=0.,red=0.,first=0.;
        if(uv.x<360.){
            // First sheet. The right hand hinge mark is the original E13 transfer.
            coat=design.r*1.131;
            red=design.g*.439;
            vec2 wing=(page+vec2(153.,-93.))/279.+vec2(.5,.375);
            if(loss==1)wing.x=loc.x;
            float wingMask=texture(die,clamp(wing,vec2(.00098),vec2(.999,.7499))).a;
            wingMask*=step(.001,wing.x)*step(wing.x,.999)*step(.001,wing.y)*step(wing.y,.7499);
            coat=max(coat,min(1.,1.58*wingMask));
        }else if(uv.x<1160.){
            vec2 spiral=(leaf+.021*wob+.013*vec2(flake,rag))/152.+vec2(.5,.375);
            if(loss==1)spiral.x=loc.x;
            float k=texture(die,clamp(spiral,vec2(.001),vec2(.999,.748))).b;
            coat=k*step(.001,spiral.x)*step(spiral.x,.999)*step(.001,spiral.y)*step(spiral.y,.7499);
        }
        float feather=hum(page*18.)+hum(page*28.)*.6;
        float lay=sat(coat*1.64+coat*(toothA*.284+feather*.169));
        float stroke=penCoverage*lay;
        float pigmentLoad=stroke*(1.07+.173*hum(page*5.)-.62*toothA);
        float chalk=penCoverage*sat(red*(.92-3.*toothA+.76*feather));
        base=vec3(.668,.506,.372)*max(.23,1.+toothA*1.89+dep);
        base=mix(base,base*vec3(.71,.312,.177),chalk);
        float reservoir=smoothstep(.61,.98,coat);
        if(uv.x>1160.){
            base*=vec3(1.147,1.158,1.209);
            broad=.14;
        }
        if(uv.x>360.&&uv.x<1160.)base*=vec3(.973,.957,.918);
        base=mix(base,vec3(.074,.029,.009)*(.94+toothA-.263*reservoir),sat(pigmentLoad));
        relief=toothA+.31*dep-.036*stroke;
        n=tooth(n,relief,.132+.063*smoothstep(-49.,-10.,page.x));
        rough=.879-.125*stroke-.035*felt-.181*reservoir;
        f0=vec3(.016);
        broad=.09;
        // Keep the wide field of the moving linen distinct from local contact.
        occlusion*=1.-.537*thick*(.53+.47*solidLoss);
        occlusion*=1.-.123*linenCast;
        occlusion*=1.-.49*exp(-max(0.,max(abs(pos.x+247.)-32.,abs(pos.z+93.)-26.))*.47);
    }else if(mat==0||mat==2||mat==10){
        // Read the fixed coordinates before taking the current light.
        // The tray, spindles and reeds have separate complete charts.
        bool oldCut=mat!=10 && uv.x<-120.;
        bool slipped=oldCut&&uv.y>991.;
        vec2 address=uv-vec2(.0,slipped?1024.:.0);
        vec4 register0=oldCut?oldTimber(address,mat==2?24.:128.):vec4(uv,pos.z,.0);
        float acrossBoard=slipped?pos.z:register0.z;
        vec2 g=register0.xy;
        float board=floor((g.x+64.)/128.);
        vec2 station=g-vec2(128.*board,0.);
        if(mat==0){
            // The fork, the cheeks of the next member and the two pinned
            // corners shade the bounced sky. The key still uses live depth.
            float stain=0.;
            if(board<.5){
                stain+=.48*gaussian((abs(station.x+17.11)-1.03)/.54);
                stain+=.68*gaussian(length(station-vec2(-10.36,-2.12))/1.713);
                stain+=.48*gaussian((length(station*vec2(.478,1.))-4.37)/.73)*sat(geom.z);
                stain+=.61*gaussian((station.x+31.)/2.71)*smoothstep(4.76,6.3,station.y);
            }else if(board<1.5){
                stain+=.602*gaussian((length(station)-4.25)/1.189);
                stain+=.46*gaussian((length((station-vec2(34.,0.))*vec2(.49,1.))-3.32)/.72)*sat(geom.z);
                stain+=.74*gaussian(length(station-vec2(10.15,-1.94))/1.59);
            }else if(board<2.5){
                stain+=.68*gaussian((length(station)-3.36)/.708);
                stain+=.56*gaussian((abs(station.x-11.01)-.96)/.724);
                stain+=.771*gaussian((station.x-6.58)/2.22)*smoothstep(.66,1.95,station.y);
                stain+=.57*exp(-max(pos.y,0.)/.44);
            }else if(board<3.5){
                stain+=.69*gaussian((station.x-2.08)/.92)+.204*gaussian((station.x-5.74)/.775);
            }else if(board<5.5)stain+=.49*gaussian((station.x-20.36)/1.97)+.32*gaussian(station.x/.62);
            occlusion*=clamp(1.-stain,.155,1.);
            g=station+vec2(.11*acrossBoard,.24*acrossBoard+.028*acrossBoard*acrossBoard+.16*sin(.44*station.x)+.033*cos(1.2*station.x));
            if(board<.5)g+=vec2(-2.06,1.32);
            if(board>1.5&&board<2.5)g+=vec2(24.3,3.81);
            if(board>2.5&&board<3.5)g+=vec2(5.13,-.491);
            if(board>5.5)g=station;
        }
        if(mat==0 && uv.x>2000.){
            g=uv-vec2(uv.x>3500.?3900.:2400.,0.);
            occlusion=1.;
        }
        if(mat==0&&uv.x>4900.){
            // The lathe turns across a single piece of walnut. Keep its grain
            // across the bevel on the same radial address even as it spins.
            vec2 blank=uv-vec2(uv.x>5040.?5080.:5000.,0.);
            float h=pos.y-14.543;
            float k=.83*blank.y+.763*h+.031*h*h;
            g=vec2(blank.x+11.54,k+.074*blank.x+.081*sin(blank.x*.922)+1.53);
        }
        if(mat==10)g=vec2(pos.x,pos.y+pos.z*.48);
        float planeID=floor((g.x+12.)/24.);
        vec2 joint=vec2(g.x-planeID*24.,g.y);
        if(mat==2){
            if(planeID<2.5){
                float reduction=planeID<1.5?1.:.765;
                vec2 u=joint/reduction;
                float r=length(u);
                float theta=atan(u.y,u.x+.00001);
                float stain=.206*gaussian((r-2.22)/.51)*(.91+.21*sin(3.*theta)+.18*hum(u*21.));
                occlusion*=(.22+.78*smoothstep(1.796,2.344,r))*(1.-stain);
                occlusion*=1.-.12*gaussian((r-3.784)/.077);
            }else if(planeID>3.5){
                occlusion*=.56;
            }
            g=joint+vec2(2.27*planeID,.72*planeID);
            g.y+=.52*cos(.50*joint.x+planeID)*(.62+.28*cos(.73*joint.y))+.35*acrossBoard;
            if(planeID==3.){
                g=joint+vec2(.11*acrossBoard+5.13,.24*acrossBoard+.028*acrossBoard*acrossBoard+.16*sin(.44*joint.x)+.033*cos(1.2*joint.x)-.491);
                float throat=length(vec2(joint.x-7.25,acrossBoard));
                occlusion*=(.42+.58*smoothstep(.574,.863,throat))*(1.-.165*gaussian((joint.x-5.642)/.93));
            }
        }
        float curve=hum(g*vec2(.13,.41)+1.9);
        float medulla=hum(vec2(.63*g.x,1.124*g.y)+curve*1.81);
        float fleck=hum(vec2(.96*g.x+2.3,g.y*7.11)+1.34*medulla);
        float fume=hum(vec2(g.x*2.637,g.y*1.771)+.242*fleck);
        float patina=hum(g*vec2(.55,1.104)+curve*2.67+.38*fleck);
        float ray=hum(g*vec2(.39,3.12));
        float burl=gaussian((g.x-15.7)/4.22)*gaussian((g.y-.47)/1.72);
        vec2 cut=vec2(g.x+.11*ray,g.y+.594*curve+.083*ray+.923*burl+.171*medulla);
        float chisel=gaussian((g.y-2.113+.081*g.x-.112*medulla)/.101)*smoothstep(5.2,8.1,g.x)*(1.-smoothstep(13.6,14.21,g.x));
        chisel+=.41*gaussian((g.y-1.61+.051*g.x+.029*ray)/.071)*smoothstep(7.2,8.8,g.x)*(1.-smoothstep(13.11,13.25,g.x));
        float roughend=smoothstep(.31,.81,abs(geom.x));
        float ribbon=sin(cut.x*1.3+cut.y*3.12)*.14;
        float cell=hum(cut*vec2(.218,11.32)+ribbon);
        vec3 col=swatch(0.,cut/vec2(29.7,16.2)+vec2(.13,.39));
        vec3 sub=swatch(0.,cut/vec2(14.21,10.23)+.71);
        float grainA=Y(col)-.309;
        float pore=hum(cut*vec2(4.06,31.8));
        float grainB=Y(sub)-.309;
        float streak=hum(cut*vec2(.255,18.));
        float growth=sin(12.1*cut.y+4.*ray+1.3*curve);
        float running=1.014+.382*ray+.487*curve+.343*streak+.093*growth+.193*cell+.192*chisel;
        running+=.328*medulla+.401*fleck+.291*patina+.119*fume;
        float ax=hum(vec2(g.x*.182,g.y*1.99)+.716*curve);
        float twist=hum(vec2(.234*cut.x,cut.y*1.824)+.89*ax);
        running+=.42*twist;
        // Curl and medullary rays run into the shoulder. A short interrupted
        // dark earlywood streak turns back under the lit face of the cheek.
        vec2 ripple=cut+vec2(.053*fleck,.077*sin(cut.x*2.31+ray*1.521)+.052*fume);
        float curl=hum(vec2(.328*ripple.x,4.63*ripple.y)+twist*.377);
        float plume=hum(vec2(.181*ripple.x,2.69*ripple.y)+.13*ray+.182*fleck);
        float wake=gaussian((ripple.y+.093*ripple.x-.682-.365*curve)*3.83)
                *gaussian((ripple.x-9.62)/6.12);
        float stops=smoothstep(.185,.453,hum(ripple*vec2(1.28,12.23))+.243*curl);
        running+=.297*curl+.357*plume-(.16+.269*medulla)*wake-.188*stops;
        float endf=smoothstep(.43,.93,abs(geom.x));
        if(mat==0&&board>2.5&&board<5.5)endf=smoothstep(.43,.93,abs(geom.y));
        if(mat==0&&board>5.5)endf=(uv.x>2000.&&uv.x<3500.)?0.:1.;
        if(mat==2&&planeID==3.)endf=smoothstep(.43,.93,abs(geom.y));
        if(oldCut)endf=smoothstep(.43,.93,register0.w);
        float endDepth=(mat==0&&board>5.5)?g.x:acrossBoard;
        float rayR=length(vec2(g.y-1.47,endDepth+2.3));
        float endg=sin(10.331*rayR+.7*ray+.8*curve+.23*sin(2.06*g.y));
        if(endf>.01)endg+=.384*hum(vec2(atan(g.y-1.47,endDepth+2.30001)*97.,rayR*2.02));
        base=pow(max(vec3(.0),col),vec3(2.12))*vec3(.925,.874,.733);
        base=mix(base,vec3(.182,.071,.022),.167)*max(.213,running+1.153*grainB+.216*pore);
        base*=mix(1.,.754+.194*endg,endf);
        relief=grainA*.61+.245*grainB+.096*pore+.09*streak+.071*growth+endf*.127*endg+.089*fume+.113*fleck+.078*twist;
        n=tooth(n,relief+.12*cell-.145*chisel-.078*stops+.078*curl,.072);
        rough=clamp(.336-.207*grainA+.157*pore+.118*streak+.081*curve+.088*cell+.128*fleck+.095*chisel+.131*medulla,.196,.581);
        f0=vec3(.038,.033,.029)*(1.014+.491*medulla+.513*fleck+.317*chisel+.202*curl);
        rough=clamp(rough-.035*plume+.064*stops,.177,.609);
        if(mat==2&&planeID<2.5){
            float rr=length(joint)/(planeID<1.5?1.:.765);
            float theta=atan(joint.y,joint.x+.00001);
            float rub=gaussian((rr-2.225-.091*sin(2.*theta))/.192)*smoothstep(-.51,.52,sin(theta+.47));
            base*=1.+.625*rub;
            f0*=1.+1.27*rub;
            rough-=.075*rub;
            occlusion*=1.-.51*gaussian((rr-1.913)/.326);
        }
        if(mat==2&&planeID==3.){
            float inside=length(vec2(joint.x-7.25,acrossBoard));
            float lip=gaussian((inside-.738)/.139)*smoothstep(.579,.903,abs(joint.y));
            rough=mix(rough,.182,lip);
            f0*=1.+lip;
            base*=1.+.33*lip;
        }
        if(mat==0&&board>1.5&&board<2.5){
            float bevel=smoothstep(.49,.97,geom.y)*smoothstep(10.,22.,station.x);
            rough*=1.-.158*bevel;
            f0*=1.+.47*bevel;
        }
        if(mat==0 && uv.x>2290. && uv.x<3460.){
            // The long, gilt reflection comes and goes on a planed facet.
            // Keep dark medulla between flashes of light.
            float lift=gaussian((g.y-.371+.215*twist-.092*curve)/.177);
            float tab=.365+.635*smoothstep(-.61,.47,twist+.446*medulla+.23*fleck);
            base*=vec3(.971,.891,.775)*(1.+.261*lift-.119*stops);
            rough=clamp(rough+.072-.11*lift+.049*medulla,.226,.572);
            f0*=.783+.21*tab+.263*lift;
            // A small dark fillet at the seat of the post. This wood is
            // stationary in the plane of the bench.
            vec2 rp=pos.xz+vec2(247.,93.);
            if(abs(rp.x)<35.&&abs(rp.y)<31.&&pos.y<51.){
                float tenon=smoothstep(10.07,10.36,pos.y);
                float cheek=gaussian((pos.y-43.1)/3.18);
                float sound=gaussian((pos.y-14.01)/1.76);
                float inside=max(.0,length(rp*vec2(1.,.754))-14.22);
                vec2 axle=vec2(rp.x,abs(rp.y)-9.8);
                float bed=length(axle)-8.67;
                float heel=length(abs(rp)-vec2(21.08,13.81))-3.862;
                float touch=clamp(exp(-max(.0,min(heel,bed))*.647),0.,1.);
                float shoulder=gaussian((length(axle)-6.41)/3.69);
                float pin=gaussian((pos.y-35.4)/2.7)*shoulder;
                float top=.56*touch*smoothstep(8.26,9.94,pos.y);
                occlusion*=1.-mix(top,.283*sound*shoulder+.284*cheek*shoulder+.279*pin,tenon);
                base*=mix(vec3(.911,.842,.847),vec3(.963,.926,.894),smoothstep(.0,8.73,inside));
                rough=clamp(.983*rough-.077*cheek+.037*sound,.196,.595);
            }
            if(uv.x>2821. && uv.x<3010.){
                // A single stock. Oil sits in two little depressions at
                // the whipping. The plane stops just under the long arris.
                float mm=3004.52-uv.x;
                float welt=.74*gaussian((mm-3.087)/1.535)+.59*gaussian((mm-6.11)/1.214);
                float fineStop=gaussian((mm-11.41+.032*fleck+.312*g.y)/.221);
                float plane=gaussian((g.y+.131-.011*(mm-16.2))/.279);
                plane*=smoothstep(10.72,12.11,mm)*(1.-smoothstep(20.6,22.5,mm));
                float polish=plane*(1.+.271*twist+.453*curve);
                // A pale pass of the knife along the arris ends in a split.
                // The fibres beyond it lie under darker oil in the cut.
                float burr=gaussian((g.y+.139-(mm-11.2)*.037+.014*ray)/.048);
                burr*=smoothstep(10.941,11.649,mm)*(1.-smoothstep(13.28,15.39,mm));
                float gum=gaussian((g.y-.248-.031*twist+.018*(mm-15.67))/.092);
                gum*=smoothstep(11.37,13.21,mm)*(1.-smoothstep(18.34,19.02,mm));
                float lineDark=gaussian((g.y+.59+.056*twist+.034*curve)/.088);
                float sap=gaussian((g.y+.673+.062*twist+.037*curve)/.097);
                base*=max(.33,1.+.191*growth+.22*plume+.34*curve+.28*streak-.391*lineDark+.317*sap);
                base*=vec3(.928,.846,.796)*(1.-.752*welt-.416*fineStop+.362*polish+.62*burr-.44*gum);
                rough=clamp(rough+.103*welt+.087*fineStop-.111*plane+.077*medulla+.05*stops,.197,.599);
                f0*=max(.15,.838+.537*polish-.49*welt-.327*fineStop+.53*burr-.37*gum-.263*lineDark);
                occlusion*=1.-.469*welt;
            }
        }
        if(mat==0&&uv.x>4900.){
            bool baseWheel=uv.x>5040.;
            vec2 blank=uv-vec2(baseWheel?5080.:5000.,0.);
            float r=length(blank);
            float h=pos.y-14.543;
            float bedding=hum(vec2(.544*blank.x,3.926*g.y)+.112*ray);
            float bruise=hum(vec2(1.733*blank.x,9.913*g.y)+.186*twist);
            float vessel=hum(vec2(5.76*blank.x,42.23*g.y)+.23*ray);
            float annual=.5+.5*cos(14.374*g.y+1.09*curl+.593*twist+.099*g.x);
            float pores=smoothstep(.147,.512,bedding+.42*bruise)*smoothstep(.031,.299,vessel)*aa(vec2(5.76*blank.x,42.23*g.y));
            float shaving=.621*annual+.417*bedding+.33*bruise;
            base*=vec3(1.184,1.076,.903)*max(.31,.809+.64*shaving-.485*pores);
            float wheel=baseWheel?1.:0.;
            float wax=smoothstep(7.18,7.821,r)*smoothstep(-1.07,-.699,h)*(1.-wheel);
            float edgeLine=gaussian((h+.831-.017*bedding)/.035);
            float burnish=(.735+.274*annual+.312*bruise)*wax;
            float patter=cos(214.*r+2.34*bedding)*aa(vec2(34.*r,0.));
            float nick=shive(blank,vec2(-1.932,6.748),vec2(-2.487,7.235),.052,.15,min(length(fwidth(blank))*.583,2.));
            // Compression ahead of the small brass key. A bruise is
            // tied to the turning stock, including its return over the bead.
            float closeKey=dot(blank,vec2(-.98301,.18355));
            float acrossKey=dot(blank,vec2(-.18355,-.98301));
            float hollow=length(vec2(acrossKey+.027*bruise,h+.255+.009*twist));
            float seat=gaussian((hollow-.249)/.046)*smoothstep(7.24,7.86,closeKey);
            float lifted=gaussian((hollow-.292)/.032)*smoothstep(7.31,7.89,closeKey);
            float lever=gaussian((h+.229+.19*acrossKey-.011*ray)/.027);
            lever*=smoothstep(7.11,7.86,closeKey)*smoothstep(-1.152,-.32,acrossKey)*(1.-smoothstep(-.231,-.195,acrossKey));
            base*=max(.31,.953-.34*nick-.157*edgeLine+.29*burnish+.049*patter-.473*seat+.289*lifted-.432*lever);
            occlusion*=1.-.43*seat;
            n=tooth(n,.031*shaving+.0083*patter-.039*pores-.047*nick,.051);
            f0*=(.93+1.171*burnish)*(1.-.539*lever+.373*lifted);
            rough=clamp(rough-.143*burnish+.052*pores-.023*shaving,.153,.518);
            occlusion*=mix(1.,.69,wheel);
        }
        if(mat==10){
            base*=.375;rough=.531+.13*pore;occlusion*=.651;f0*=.87;
            if(pos.y<-.31){
                // Ambient contact of the actual bobbins and piles. The receivers
                // include a strip of desk that is outside the moving light field.
                vec2 p=pos.xz;
                float closeL=length(p-vec2(218.,-227.))-.883*11.39;
                float closeB=length(p-vec2(251.,-259.))-1.286*11.39;
                float closeC=length(p+vec2(413.,161.))-1.263*11.39;
                float closeD=length(p+vec2(399.,130.))-.91*11.39;
                float foot=min(min(closeL,closeB),min(closeC,closeD));
                vec2 a=abs(mat2(.99305,.11773,-.11773,.99305)*(p+vec2(220.,244.)))-vec2(61.,38.)*.99;
                vec2 b=abs(mat2(.992928,-.118719,.118719,.992928)*(p-vec2(363.,-207.)))-vec2(76.,29.5)*.99;
                vec2 c=abs(mat2(.99762,-.06895,.06895,.99762)*(p+vec2(347.,120.)))-vec2(31.,118.5)*.99;
                float books=min(min(max(a.x,a.y),max(b.x,b.y)),max(c.x,c.y));
                float under=exp(-max(0.,min(foot,books))*.427);
                occlusion*=1.-.777*under;
                sunK*=1.-.712*under;
            }
        }
    }else if(mat==3||mat==4||mat==11){
        vec3 s=swatch(3.,uv/6.4+.5);
        float pit=hum(uv*9.34)+.29*hum(uv*31.);
        float bruise=hum(uv*3.15)+.63*hum(uv*6.612);
        float arc=length(uv);
        float worn=smoothstep(.862,1.251,arc)*(.52+.48*sin(atan(uv.y,uv.x+.00001)+.91));
        float tool=hum(uv*vec2(2.7,36.))+.285*sin(68.*arc)*aa(vec2(arc*10.86));
        float noise=(Y(s)-.34);
        n=tooth(n,.64*noise+.232*pit+.068*tool+.267*bruise,.077);
        metal=1.;base=vec3(.029,.022,.017);
        rough=clamp((mat==4?.37:.321)+.147*tool+.124*pit-.123*worn,.16,.61);
        f0=mix(vec3(.092,.098,.109),vec3(.379,.336,.283),worn)*(1.+.683*pit+1.21*noise+.19*bruise);
        f0*=1.-.221*smoothstep(15.,24.,pos.x);
        if(mat==3){
            // The rim of the pin took the hammer. The file was lifted before
            // completing the sweep. Brighten its ground edge in reflection.
            float th=atan(uv.y,uv.x+.00001);
            float stroke=sin(th-.216);
            float plane=smoothstep(.52,.943,stroke+.29*bruise);
            float forged=smoothstep(.63,1.19,arc)*(.417+.78*plane);
            float sweep=gaussian((arc+.026*tool-1.13-.042*cos(th*4.))/.045)*smoothstep(-.13,.84,stroke);
            float incis=gaussian((uv.y+.275*uv.x-.181)/.036)*gaussian((uv.x+.497)/.241);
            f0*=mix(vec3(1.025,1.023,1.04),vec3(1.37,1.416,1.524),sat(forged));
            f0*=1.+.77*sweep-.39*incis;
            rough=clamp(rough+.071*incis-.041*plane-.047*sweep,.153,.638);
        }
        if(mat==4){f0*=.56;base*=.42;
            if(arc>4.){rough=.233;f0=vec3(.156,.136,.123);}}
        if(mat==4 && uv.x< -19.){
            vec2 guideUV=uv+vec2(28.,0.);
            float bore=length(guideUV);
            float rub=gaussian((bore-.968)/.198)*smoothstep(-.786,.437,-guideUV.x);
            rough=clamp(.347+.21*pit-.142*rub,.16,.53);
            base=vec3(.046,.029,.024)*(.68+.51*noise+.37*bruise);
            f0=mix(vec3(.189,.207,.233),vec3(.511,.447,.339),rub)*(.927+1.12*noise+.417*bruise);
            occlusion*=.423+.577*smoothstep(.771,1.024,bore);
        }
        if(mat==11){
            float th=atan(uv.y,uv.x+.00001);
            float brass=gaussian((arc+.017*pit-2.935)/.154)*(.61+.39*cos(2.*th-.63));
            float wedge=gaussian((th+.87-.091*pit)/.168)*smoothstep(1.74,2.49,arc);
            float groove=gaussian((arc-2.672)/.077);
            float edge=gaussian((arc+.007*tool-2.979)/.037)+gaussian((arc-1.24)/.121);
            float oxide=smoothstep(.0,.66,bruise)*(.46+.54*cos(.89+th));
            float polish=sat(.251+.763*brass+.64*edge+.77*wedge-.21*oxide);
            f0=mix(vec3(.173,.072,.021),vec3(.716,.399,.131),polish);
            f0*=1.+.23*tool+.486*noise+.22*pit;
            f0*=1.-.56*groove;
            base=mix(vec3(.081,.039,.013),vec3(.039,.074,.052),oxide*.42);
            base*=1.+.34*noise+.51*bruise;
            rough=clamp(.342-.184*polish+.061*tool+.023*pit,.144,.533);
            occlusion*=1.-.49*groove;
        }
    }else if(mat==5||mat==9){
        vec3 l=swatch(1.,uv/13.+.26);
        float fur=hum(uv*9.18);
        float sc=Y(l)-.213;
        float wax=hum(uv*vec2(1.,.44));
        float daub=hum(uv*vec2(2.22,2.77)+wax*.415)+.424*hum(uv*7.6);
        base=(mat==5?vec3(.192,.044,.013):vec3(.436,.172,.069))*max(.31,1.+sc*4.11+.37*wax+.437*fur+.37*daub);
        n=tooth(n,.92*sc+.193*fur+.134*daub,.134);
        rough=clamp(.439-.41*sc+.127*fur+.143*wax+.087*daub,.27,.642);
        float dry=hum(vec2(uv.x*7.47,uv.y*2.21)+daub*.84);
        float scarf=gaussian((uv.x-11.14-.195*uv.y)/1.35);
        float glaze=.651*scarf+.187*dry+.162*wax;
        f0=vec3(.055,.040,.029)*(1.06+.48*glaze+.28*sc);
        rough=clamp(rough-.086*glaze,.234,.62);
        if(mat==5){
            base*=.933+.117*dry+.137*scarf;
            occlusion*=1.-.199*gaussian((uv.x-12.97-.184*uv.y)/.764);
        }
        occlusion*=.334+.666*smoothstep(.734,4.39,uv.y);
        float groov=min(abs(uv.y-7.79),min(abs(uv.x+.533),abs(uv.x-21.57)));
        float hole=min(length(uv-vec2(.0,1.26)),length(uv-vec2(21.,1.26)));
        occlusion*=(1.-.692*gaussian(groov/.244))*(1.-.761*gaussian((hole-.594)/.497));
    }else if(mat==6||mat==7||mat==8){
        // Only mat 6, on the sewing thread on the inner four cuts.
        // Keep its grain on the same length whatever finish is selected.
        float wick=mat==6 && uv.x< -1200.?1600.:mat==6 && uv.x< -500.?800.:0.;
        float along=uv.x+wick;
        float a=along+sin(uv.y)*.031;
        float turn=uv.y*7.+a*38.;
        float lay=sin(turn)*aa(vec2(turn/6.28,0.));
        float weft=hum(vec2(uv.y*3.5,a*19.));
        float dark=smoothstep(-79.,-43.,pos.x);
        base=(mat==8?vec3(.382,.172,.068):mat==6?vec3(.671,.393,.144):mix(vec3(.028,.008,.003),vec3(.644,.362,.119),dark));
        base*=.925+.253*lay+.32*weft+.31*hum(vec2(along,uv.y*.93));
        n=tooth(n,.043*lay+.068*weft,.051);
        rough=.49+.06*weft;
        fibre=1.;f0=vec3(.038,.033,.026);
        if(mat==8)fibre=.365;
        if(mat==8&&uv.x>500.){
            // A short dark madder binding. It follows a station on the live cord.
            base*=vec3(.83,.169,.115);rough=.541;fibre=.124;
            f0*=.67;
        }
        float lash=smoothstep(.73,1.2,abs(pos.z))*smoothstep(.25,1.63,pos.y);
        if(mat==6 && pos.y>1.){
            occlusion*=mix(1.,.66+.27*smoothstep(.01,.63,abs(dot(geom,v))),lash);
            fibre*=1.-.13*lash;
        }
        if(wick>0.){
            // A little of the same dark beeswax rubbed along the low
            // stitches. The pressure varies at the scale of a few bites.
            float rubbed=(wick>1000.?.821:.472)*(.874+.106*cos(.563*along)+.066*sin(1.81*along));
            base*=mix(vec3(1.),vec3(.536,.472,.42),rubbed);
            fibre*=1.-.883*rubbed;
            f0*=1.-.552*rubbed;
            rough+=.104*rubbed;
        }
        if(mat==6 && uv.x>1070.){
            // The same silk in the shadow between plies. Fewer visible scales.
            base*=vec3(.291,.238,.212);
            occlusion*=.42;fibre*=.115;rough+=.119;f0*=.36;
        }
        if(mat==7){
            float gap=smoothstep(.014,.674,pos.y);
            fibre=mix(.012,.93,gap);
            f0*=mix(.046,.75,gap)*mix(.68,1.,dark);
            occlusion*=mix(.52,1.,gap);
            rough+=.143*(1.-gap);
        }
    }else if(mat==12){
        base=vec3(.78,.68,.51);
        rough=.878;
        fibre=.158+.142*smoothstep(.062,.218,pos.y);
    }else{
        base=mat==13?vec3(.014,.005,.002):vec3(.05,.026,.012)*(.91+.52*hum(pos.xy*.066));
        occlusion=.282;f0=vec3(.006);rough=.89;
    }
    float nl=max(0.,dot(n,light));
    float ndv=sat(dot(n,v));
    vec3 r=reflect(-v,n);
    vec3 env=shop(r,rough)*vec3(.222,.184,.156)+joineryRoom(r,rough)*(.145+.725*pool);
    if(mat==3||mat==4)env=mix(env,joineryRoom(r,rough)*.393+vec3(.17,.161,.152),.69);
    float upness=sat(n.y*.5+.5);
    vec3 ceiling=mix(vec3(.041,.035,.036),vec3(.121,.153,.178),upness);
    vec3 pageBounce=vec3(.34,.155,.082)*(.51-.397*n.y)*(.296+.704*pool);
    vec3 wall=normalize(vec3(-1.,.54,.47));
    float softLeft=pow(sat(dot(n,wall)*.75+.246),2.5);
    float softRight=sat(dot(n,normalize(vec3(1.,.53,.21))));
    float bounce=softLeft+.28*softRight;
    if(mat==1||mat==12||mat==14||mat==10)bounce=0.;
    if(mat==6||mat==7||mat==8)bounce*=.36;
    if(mat==7&&pos.y<.15)bounce=0.;
    ceiling+=vec3(.491,.412,.331)*bounce*(.45+.55*pool);
    float sidepane=gaussian((r.y-.15+.084*r.x)/(.04+.38*rough))*gaussian((r.x+.701)/(.076+.76*rough))*smoothstep(.06,.54,r.z);
    float upper=gaussian((r.y-.69-.09*r.x)/(.039+.296*rough))*gaussian((r.x+.34)/.66)*smoothstep(.08,.49,r.z);
    float low=gaussian((r.y+.43)/(.099+.27*rough))*smoothstep(.08,.74,r.z);
    if(mat==0||mat==2||mat==3||mat==5||mat==9||mat==11)env+=vec3(.89,.914,1.)*(1.51*sidepane+.53*upper)+vec3(.52,.217,.106)*low;
    if(mat==0&&uv.x>4900.&&uv.x<5040.){
        float pane=gaussian((r.y-.528-.189*r.x)/(.047+.291*rough))*gaussian((r.x+.68)/.394);
        float strip=gaussian((r.y-.18+.209*r.x)/(.02+.144*rough))*gaussian((r.x+.67)/.571);
        env+=vec3(1.,.751,.43)*(5.453*pane+3.849*strip);
    }
    if(mat==11){
        float slit=gaussian((r.y+.027+r.x*.71)/(.023+.43*rough));
        // Two narrow specular returns, separated in the turned rims.
        float rimA=gaussian((r.x+.587-.16*r.y)/(.033+.118*rough))*smoothstep(-.218,.317,r.y);
        float rimB=gaussian((r.y-.178-.145*r.x)/(.021+.217*rough))*gaussian((r.x-.416)/.496);
        float corner=gaussian((r.y-.72+.173*r.x)/(.037+.268*rough))*gaussian((r.x+.367)/.421);
        env+=vec3(.91,.821,.72)*(.139+.76*slit+.811*upper+.12*sidepane);
        env+=vec3(.782,.88,1.)*(1.04*rimA+1.923*corner)+vec3(1.,.625,.19)*2.429*rimB;
    }
    if(mat==3||mat==4)env+=vec3(.74,.849,1.)*(.586*sidepane+.164*upper)+vec3(.15,.12,.092)*low;
    if(mat==5||mat==9){
        float waxLight=gaussian((r.x+.818)/(.13+.36*rough))*gaussian((r.y-.247)/(.071+.63*rough))*smoothstep(-.887,-.31,r.z);
        env=1.308*env+vec3(1.1,.863,.685)*2.104*waxLight;
    }
    vec3 fren=f0+(1.-f0)*pow(1.-ndv,5.)*(.68-.28*rough);
    vec3 fill=(base*(ceiling+pageBounce)+fren*env*(1.-.613*rough))*occlusion;
    // Negative fill in the room. The dark wood to the right of the
    // bench cuts some of the broad return close to the work surface.
    // All positions in mm. Independent of the sun, viewpoint and time.
    float nearSide=pos.z+.069*pos.x;
    float flagSide=gaussian((pos.x-79.)/98.)*gaussian((nearSide-61.)/45.);
    flagSide*=smoothstep(7.,46.,nearSide)*(1.-smoothstep(3.,63.,pos.y));
    fill*=1.-0.643*flagSide;
    vec3 sunColour=vec3(2.12,1.521,1.023);
    vec3 halfdir=normalize(v+light);
    vec3 directFresnel=f0+(1.-f0)*pow(1.-sat(dot(v,halfdir)),5.);
    vec3 sun=sunColour*pool*visible*sunK*((nl+broad*.18)*base+directFresnel*min(65.,gleam(n,v,light,rough))*nl*2.26);
    sun+=fibre*vec3(1.57,.972,.447)*visible*pool*(.208+1.73*pow(1.-ndv,2.4));
    if(mat!=1&&mat!=10&&mat!=14&&mat!=12){
        // A moving layer of cloth intercepts part of the window and
        // favours warm indirect return. Keep the colder turned edges.
        sun*=mix(vec3(1.),vec3(1.13,.847,.522),linenCast);
        fill*=1.-.298*linenCast;
    }
    // Along the crown of the twist, backlit unspun fibres return a narrow forward lobe.
    if(mat==6||mat==7||mat==8){
        float edge=smoothstep(.04,.61,dot(geom,light));
        float fringe=smoothstep(.22,.91,1.-ndv);
        float stitch=mat==6 && uv.x< -1200.?1600.:mat==6 && uv.x< -500.?800.:0.;
        float graz=mix(1.,1.41,hum(vec2((uv.x+stitch)*2.2,uv.y*4.1))+.5);
        sun+=vec3(1.154,.803,.374)*fibre*pool*graz*(.11+.89*visible)*(.174*edge+.372*edge*fringe);
    }
    if(mat==1||mat==12){
        fill*=mix(.703,1.,smoothstep(-172.,-22.,pos.z));
        fill*=mix(vec3(1.183,.897,.731),vec3(1.),visible);
        // Window shadow and studs show through the cloth in different densities.
        fill*=1.-.348*solidLoss*linenCast;
        // The broad daylight contribution is also lessened over the
        // actual moving obstruction. Leave the ink in the return.
        fill*=1.-.127*linenCast;
    }
    if(mat==10||mat==11){
        // A broken view of the window high in the varnish of the back pieces.
        float streak=gaussian((r.y+.52*r.x-.27)/.17)*smoothstep(.33,.93,-r.z)
             +.47*gaussian((r.y-.33)/.35)*smoothstep(.35,.92,-r.x);
        fill=fill*.81+vec3(.296,.171,.091)*streak*(.142+.772*pool)*sat((pos.y+.01)/9.);
        fill*=.67+.33*smoothstep(.0,4.64,pos.y);
    }
    if(mat==0||mat==2){
        float glancing=pow(1.-sat(dot(v,geom)),2.15)*smoothstep(.17,.88,n.y);
        sun+=sunColour*visible*pool*glancing*f0*(1.96+1.74*max(n.y,0.))*(uv.x>2290.?.523:1.);
    }
    if(mat==1 && uv.x>1160.){
        // Paper supported by the mould wires. The denser knots stop light.
        vec2 sheet=vec2(uv.y,uv.x-1410.);
        float pulp=hum(vec2(sheet.x*1.37,sheet.y*4.1));
        float core=hum(sheet*.079);
        float warp=hum(vec2(.149*sheet.x,.22*sheet.y)+1.233);
        float wire=sheet.x+.016*sheet.y+.221*hum(sheet*.056)+3.12+.072*core+.047*warp;
        wire+=.167*gaussian((sheet.y-63.)/5.36)*gaussian((sheet.x+13.)/6.);
        float chain=abs(fract(wire/20.16)-.5);
        float gap=.84+.41*sin(sheet.y*.074+.66*wire)+.214*core;
        float vein=exp(-square(chain*121.))*gap;
        float pageBar=sheet.y-.037*sheet.x+.11*core+.05*warp+.04*hum(sheet*.067);
        float bar=cos(pageBar*6.427+.133*pulp+.171*hum(sheet*.078))*.5+.5;
        float small=aa(sheet*.97)*(.611+.53*core+.134*warp);
        float edge=min(54.-abs(sheet.x),min(sheet.y,82.-sheet.y));
        float rag=hum(vec2(.61*sheet.x,4.34*sheet.y))+.61*hum(vec2(4.3*sheet.x,1.29*sheet.y));
        float deckle=max(0.,edge+.168*pulp+.095*rag+.131*warp);
        float edgeLine=gaussian((deckle-.43-.16*core)/.396);
        float edgeSpot=gaussian(deckle/2.87)*(.71+.63*core+.423*warp);
        float through=smoothstep(.015,.65,-dot(geom,light));
        float under;
        float trans=sectionShadow(-geom,under,.239/max(.186,abs(dot(geom,light))));
        float depthBias=(.889+.207*vein+.221*small*bar+.392*rag+.194*pulp+.144*core+.116*warp);
        float flag=.15+.85*trans;
        float halo=exp(-deckle*1.48)*(.764+.29*rag);
        sun+=vec3(.878,.674,.428)*through*flag*pool*(.78+.349*halo+.14*edgeLine)*depthBias;
        fill+=vec3(.084,.076,.061)*(.35+through)*depthBias;
        vec3 honey=vec3(1.)-vec3(.035,.128,.247)*(edgeSpot+.267*edgeLine);
        honey*=1.-vec3(.397,.583,.694)*min(1.,mould(sheet));
        fill*=(1.-.052*small*bar+.039*vein-.092*edgeLine)*honey;
        sun*=(1.-.047*small*bar+.042*vein-.065*edgeLine)*honey;
    }
    if(mat==14){
        // Warm boards in the darkness, catching a little room return.
        float u=pos.x+.21*pos.y;
        float fall=.91*gaussian((pos.y-51.)/82.);
        float longgrain=hum(vec2(.036*pos.x,.64*pos.y))+.53*hum(pos.xy*vec2(.013,.255));
        float glow=gaussian((u+107.)/133.)+.53*gaussian((u-221.)/86.);
        float slope=.36+.64*smoothstep(-170.,28.,pos.x);
        fill*=.82;
        fill+=vec3(.028,.015,.008)*(.26+.73*fall)*(.61+.74*glow+.115*longgrain)*slope;
        sun*=.328;
        // Vertical joint between unequal boards. Only at the back of the shop.
        float phase=(pos.x+.73*hum(vec2(.023*pos.x,.012*pos.y)))/96.8+.095;
        float joint=gaussian((fract(phase+.5)-.5)/.013);
        float line=exp(-max(pos.y,0.)*.017);
        fill*=.851*(1.-.219*joint-.293*line+.084*hum(vec2(phase*7.13,.027*pos.y)));
        fill+=vec3(.0059,.0031,.0012)*gaussian((pos.x+66.)/79.)*gaussian((pos.y-120.)/87.);
    }
