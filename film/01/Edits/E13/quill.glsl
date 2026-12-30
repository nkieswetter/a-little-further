// @helpers
const float tau2=6.283185307;
float square(float x){return x*x;}
float gaussian(float x){return exp(-x*x);}
float hum(vec2 p){return grain(p)-.5;}
float aa(vec2 a){vec2 k=fwidth(a);return 1.-smoothstep(.28,.93,max(k.x,k.y));}
float noise3(vec2 uv0){return hum(uv0)+.54*hum(uv0*2.78+7.003)+.21*hum(uv0*7.94+13.);}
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
float blocker(vec2 q,float z,vec2 gradient){
    vec2 pix=q*2048.-.5;
    vec2 cell=floor(pix);
    vec2 a=fract(pix);
    vec4 sampleZ=textureGather(depth,q);
    float baseZ=z-dot(gradient,a);
    vec4 s=step(baseZ+vec4(gradient.y,gradient.x+gradient.y,gradient.x,0.),sampleZ);
    return mix(mix(s.w,s.z,a.x),mix(s.x,s.y,a.x),a.y);
}
float windowShadow(vec3 geom,out float thickness){
    // PCSS on the depth of the live submission. Distances here are millimetres.
    vec3 a=L.xyz/L.w*.5+.5;
    const float pitch=240./2048.;
    vec3 right=normalize(cross(vec3(0,1,0),light));
    vec3 upward=cross(light,right);
    vec2 grad=vec2(dot(geom,right),dot(geom,upward))*(pitch/800.)/max(.19,dot(geom,light));
    float bias=(.042+.10*square(1.-sat(dot(geom,light))))/800.;
    float z=a.z-bias;
    float bz=texelFetch(depth,clamp(ivec2(2048.*a.xy),ivec2(0),ivec2(2047)),0).r;
    thickness=clamp(800.*(a.z-bz),0.,80.);
    if(min(min(a.x,a.y),1.-max(a.x,a.y))<.01)return 1.;
    float dist=0.,denom=.015;
    for(int j=0;j<13;j++){
        float angle=2.399963*float(j);
        vec2 k=vec2(cos(angle),sin(angle))*sqrt(float(j))*2.06;
        ivec2 cell=ivec2(2048.*a.xy+k);
        float d=800.*(z+dot(grad,vec2(cell)+.5-a.xy*2048.)-texelFetch(depth,cell,0).r);
        float ok=smoothstep(.0,.22,d);
        dist+=clamp(d,0.,35.)*ok;
        denom+=ok;
    }
    float penumbra=clamp(.35+.38*dist/denom,.35,13.4);
    float value=0.;
    for(int j=0;j<26;j++){
        float ph=2.399963*float(j);
        vec2 o=vec2(cos(ph),sin(ph))*sqrt((float(j)+.23)/26.)*penumbra;
        value+=blocker(a.xy+o/2048.,z+dot(grad,o),grad);
    }
    return value/26.;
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
    vec3 groundpos=pos-light*(pos.y/light.y);
    vec2 q=groundpos.xz;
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
    return (.009+1.17*d*rake*pane+.172*second+.817*back+.056*foot)*(.175+.825*edge)*rim*crossbar*drape+sill;
}
// @fabric
    float weft=.5+.5*sin(uv.y*4.+uv.x*26.);
    float lam=.79+.18*weft;
    float tau=.16,ib=.13;
    float self=.063+1.188*sunPool(P*20.)*(.37+.63*abs(dot(n,light)));
    float curl=.177*pow(1.-sat(nv),3.),hair=.067*weft;
// @base
    vec3 pos=20.*P;
    vec3 geom=n;
    float thick;
    float visible=windowShadow(geom,thick);
    float pool=sunPool(pos);
    vec3 base=vec3(.18,.083,.028);
    vec3 f0=vec3(.038);
    float rough=.45,occlusion=1.,metal=0.,fibre=0.,relief=0.;
    float sunK=1.,broad=0.;
    if(mat==1){

// @finish
        vec2 page=uv.yx*2.+vec2(0.,30.);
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
        float dep=.019*impression+.093*noise3(page*.075)+.073*hum(uvp*2.35);
        vec2 xy=vec2(h/3.88+.5,u*1.395+.5);
        vec2 reg=loc;
        reg+=.000293*wob+.000223*vec2(rag,flake);
        vec4 design=mix(vec4(ink,pigment),texture(die,clamp(reg,vec2(.0001),vec2(.999,.7499))),.472);
        design*=step(.001,loc.x)*step(loc.x,.999)*step(.001,loc.y)*step(loc.y,.7499);
        float rx=loc.x*240.-121.;
        float line1=.165*(-31.-rx)+.26*sin((rx+31.)*.16)+.037*sin((rx+31.)*.62);
        float regular=page.y-line1;
        float halo=abs(regular+.010*broadFibre+.028*hum(page*4.72)+.034*hum(page*12.7));
        float fw=max(fwidth(regular)*.61,.004);
        float width=.051+.029*hum(page*.72)+.028*hum(page*2.7);
        float first=1.-smoothstep(width-fw,width+fw,halo);
        first*=smoothstep(-112.,-101.,rx)*(1.-smoothstep(-45.,-34.,rx));
        float feather=hum(page*18.)+hum(page*28.)*.6;
        first=max(0.,first+first*(1.-first)*feather*.89);
        float lay=sat(design.r*1.54+design.b*(.247+toothA*.614+feather*.197));
        // Reserved alpha of the drawing carries a black/white press proof.
        float penCoverage=1.-texture(die,vec2(.25,.25)).a;
        float stroke=penCoverage*max(lay,first*.94);
        float pigmentLoad=stroke*(1.07+.173*hum(page*5.)-.62*toothA);
        float chalk=penCoverage*sat(design.g*.63*(.92-3.*toothA+.76*feather));
        base=vec3(.668,.506,.372)*max(.23,1.+toothA*1.89+dep);
        base=mix(base,base*vec3(.71,.312,.177),chalk);
        float reservoir=smoothstep(.61,.98,design.r)*smoothstep(-43.,4.,page.x);
        base=mix(base,vec3(.074,.029,.009)*(.94+toothA-.263*reservoir),sat(pigmentLoad));
        relief=toothA+.31*dep-.036*stroke;
        n=tooth(n,relief,.132+.063*smoothstep(-49.,-10.,page.x));
        rough=.879-.125*stroke-.035*felt-.181*reservoir;
        f0=vec3(.016);
        broad=.09;
        occlusion*=1.-.51*(1.-visible)*exp(-max(0.,thick)*.51);
        occlusion*=1.-.39*exp(-max(0.,length((page+vec2(31.,0.))*vec2(.783,1.))-4.361)*.827);
    }else if(mat==0||mat==2||mat==10){
        vec2 g=uv;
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
            g=station+vec2(.11*pos.z,.24*pos.z+.028*pos.z*pos.z+.16*sin(.44*station.x)+.033*cos(1.2*station.x));
            if(board<.5)g+=vec2(-2.06,1.32);
            if(board>1.5&&board<2.5)g+=vec2(24.3,3.81);
            if(board>2.5&&board<3.5)g+=vec2(5.13,-.491);
            if(board>5.5)g=station;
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
            g.y+=.52*cos(.50*joint.x+planeID)*(.62+.28*cos(.73*joint.y))+.35*pos.z;
            if(planeID==3.){
                g=joint+vec2(.11*pos.z+5.13,.24*pos.z+.028*pos.z*pos.z+.16*sin(.44*joint.x)+.033*cos(1.2*joint.x)-.491);
                float throat=length(vec2(joint.x-7.25,pos.z));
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
        if(mat==0&&board>5.5)endf=1.;
        if(mat==2&&planeID==3.)endf=smoothstep(.43,.93,abs(geom.y));
        float rayR=length(vec2(g.y-1.47,pos.z+2.3));
        float endg=sin(10.331*rayR+.7*ray+.8*curve+.23*sin(2.06*g.y));
        if(endf>.01)endg+=.384*hum(vec2(atan(g.y-1.47,pos.z+2.30001)*97.,rayR*2.02));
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
            float inside=length(vec2(joint.x-7.25,pos.z));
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
        if(mat==10){
            base*=.375;rough=.531+.13*pore;occlusion*=.651;f0*=.87;
            if(pos.y<-.31){
                float closeL=length(pos.xz+vec2(11.,155.))-.86*11.9;
                float closeB=length(pos.xz+vec2(59.,189.))-1.47*11.9;
                occlusion*=1.-.786*exp(-max(0.,min(closeL,closeB))*.44);
                sunK*=1.-.89*exp(-max(0.,length(pos.xz+vec2(8.,150.))-11.)*.21);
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
            base=vec3(.039,.027,.021)*(.68+.51*noise+.37*bruise);
            f0=mix(vec3(.189,.207,.233),vec3(.511,.447,.339),rub)*(.927+1.12*noise+.417*bruise);
            occlusion*=.423+.577*smoothstep(.771,1.024,bore);
        }
        if(mat==11){f0=vec3(.133,.066,.024);base=vec3(.053,.026,.009);rough=.29;}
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
        float a=uv.x+sin(uv.y)*.031;
        float turn=uv.y*7.+a*38.;
        float lay=sin(turn)*aa(vec2(turn/6.28,0.));
        float weft=hum(vec2(uv.y*3.5,a*19.));
        float dark=smoothstep(-79.,-43.,pos.x);
        base=(mat==8?vec3(.382,.172,.068):mat==6?vec3(.671,.393,.144):mix(vec3(.028,.008,.003),vec3(.644,.362,.119),dark));
        base*=.925+.253*lay+.32*weft+.31*hum(vec2(uv.x,uv.y*.93));
        n=tooth(n,.043*lay+.068*weft,.051);
        rough=.49+.06*weft;
        fibre=1.;f0=vec3(.038,.033,.026);
        if(mat==8)fibre=.365;
        float lash=smoothstep(.73,1.2,abs(pos.z))*smoothstep(.25,1.63,pos.y);
        if(mat==6 && pos.y>1.){
            occlusion*=mix(1.,.66+.27*smoothstep(.01,.63,abs(dot(geom,v))),lash);
            fibre*=1.-.13*lash;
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
        rough=.84;
        fibre=.3;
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
    if(mat==3||mat==4)env+=vec3(.74,.849,1.)*(.586*sidepane+.164*upper)+vec3(.15,.12,.092)*low;
    if(mat==5||mat==9){
        float waxLight=gaussian((r.x+.818)/(.13+.36*rough))*gaussian((r.y-.247)/(.071+.63*rough))*smoothstep(-.887,-.31,r.z);
        env=1.308*env+vec3(1.1,.863,.685)*2.104*waxLight;
    }
    vec3 fren=f0+(1.-f0)*pow(1.-ndv,5.)*(.68-.28*rough);
    vec3 fill=(base*(ceiling+pageBounce)+fren*env*(1.-.613*rough))*occlusion;
    vec3 sunColour=vec3(2.12,1.521,1.023);
    vec3 halfdir=normalize(v+light);
    vec3 directFresnel=f0+(1.-f0)*pow(1.-sat(dot(v,halfdir)),5.);
    vec3 sun=sunColour*pool*visible*sunK*((nl+broad*.18)*base+directFresnel*min(65.,gleam(n,v,light,rough))*nl*2.26);
    sun+=fibre*vec3(1.57,.972,.447)*visible*pool*(.208+1.73*pow(1.-ndv,2.4));
    // Along the crown of the twist, backlit unspun fibres return a narrow forward lobe.
    if(mat==6||mat==7||mat==8){
        float edge=smoothstep(.04,.61,dot(geom,light));
        float fringe=smoothstep(.22,.91,1.-ndv);
        float graz=mix(1.,1.41,hum(vec2(uv.x*2.2,uv.y*4.1))+.5);
        sun+=vec3(1.154,.803,.374)*fibre*pool*graz*(.11+.89*visible)*(.174*edge+.372*edge*fringe);
    }
    if(mat==1||mat==12){
        fill*=mix(.419,1.,smoothstep(-120.,-4.,pos.z));
        fill*=mix(vec3(1.24,.87,.682),vec3(1.),visible);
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
        sun+=sunColour*visible*pool*glancing*f0*(1.96+1.74*max(n.y,0.));
    }
    if(mat==14)fill*=.93;
