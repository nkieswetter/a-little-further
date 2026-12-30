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


vec3 blueGlobe(vec3 n,vec3 v,float nv,float ink,vec3 pigment,float t,vec2 uv,float held){
    // Thin outer tangent. Trace the inner radius separately. The great
    // circle shadow and slant depth come from the same normal and sun.
    float k=1.018;
    float chord=nv*nv-(1.-1./(k*k));
    float ray=sqrt(max(.0,chord));
    vec3 ns=normalize(n-v*(nv-ray));
    vec3 beam=normalize(vec3(-.761,.478,.361-.697*smoothstep(4104.,4188.,t)));
    float noon=dot(beam,ns);
    float sun0=smoothstep(-.069,.43,noon);
    float day=sat(noon);
    float height=max(.0,sqrt(max(.0,1.-nv*nv))*k-1.);
    float ozone=exp(-319.*height);
    float haze=exp(-6.71*ray);
    float clamped=smoothstep(-.38,.296,noon+.067);
    float light0=pow(day,.664);
    float r=length(uv*vec2(.0199,.0117));
    float lat=uv.x*.13089969;
    float shelf=1.-smoothstep(.054,.241,abs(pigment.y-.381));
    float islands=smoothstep(.411,.631,pigment.y);
    vec2 strip=uv*vec2(14.733,7.11);
    float flow=lace(strip)+.356*lace(strip*3.984+pigment.x*2.);
    float high=lace(strip*5.71+flow*.61);
    float shadow=lace(strip*.173+11.91);
    float polar=smoothstep(1.017,1.392,abs(lat)+.097*shadow);
    vec3 ocean=mix(vec3(.0017,.0084,.052),vec3(.0067,.043,.137),sat(.297+.76*pigment.x+.308*shadow));
    ocean+=vec3(.0,.134,.162)*shelf;
    vec3 coast=mix(vec3(.071,.121,.077),vec3(.364,.229,.114),sat(.673+.467*shadow+.19*flow));
    vec3 earth=mix(ocean,coast,islands);
    earth=mix(earth,vec3(.731,.764,.809),polar);
    float stream=gauss((dot(reflect(-v,ns),beam)-1.)/.024);
    earth+=vec3(1.083,.89,.713)*stream*(.24+.301*pigment.x)*(1.-islands);
    float body=smoothstep(.037,.72,ink+flow*.09+.061*high+.134*(pigment.x-.591));
    float cloud=body*.881+smoothstep(.041,.38,ink)*.101;
    float wisp=smoothstep(.124,.847,pigment.z)*(.637+.186*flow);
    float rope=.174*smoothstep(.137,.841,ink)*smoothstep(.519,.69,pigment.x);
    float hill=.0017*(ink+.108*pigment.x+.056*flow);
    vec3 tip=relief(n,hill,ns,.57);
    float side=sat(dot(tip,beam));
    vec3 rain=vec3(.762,.831,.917)*(.725+.271*side+.236*flow+.097*high+.164*pigment.x+rope);
    float inner=gauss((ink-.157)/.213);
    earth*=1.-.35*inner;
    earth=mix(earth,rain,sat(cloud));
    earth=mix(earth,vec3(.76,.86,.97),wisp);
    vec3 ice=mix(vec3(.021,.057,.167),vec3(.147,.511,.976),haze);
    vec3 depth=vec3(.0021,.0081,.032);
    vec3 twilight=vec3(.27,.048,.005)*gauss((noon+.017)/.034)*(.167+.833*cloud)*(.091+.457*haze);
    vec3 shore=earth*light0*(vec3(.864,.992,1.15)*sun0+vec3(.257,.116,.066)*(1.-sun0));
    shore+=depth*clamped+.00237*earth;
    shore+=vec3(.0043,.014,.039)*(.149+.851*clamped)*(.13+.77*cloud);
    shore=shore*(.941-.742*haze)+ice*clamped*(.093+.909*haze);
    vec3 rim=vec3(.081,.391,1.372)*(ozone+.153*exp(-111.*height))*clamped;
    rim+=vec3(.66,1.06,1.194)*exp(-647.*height)*sun0;
    vec3 full=mix(rim,shore,smoothstep(-.00041,.006, chord));
    full+=twilight*ozone;
    float unroll=smoothstep(4057.5,4068.,t);
    float line=exp(-484.*abs(chord));
    vec3 ribbon=vec3(.051,.371,1.874)*(line+.49*exp(-116.*abs(chord)))*clamped;
    float read=smoothstep(4061.,4088.,t);
    return mix(ribbon,full,read)*(.38+.62*unroll)*smoothstep(4057.51,4057.83,t)*held;
}
vec3 card(vec3 p,vec3 Nf,vec3 V,vec3 key,vec2 coords,vec4 strokes,float t,float kind,float shade) {
    // Side-lit cotton. A warm turned edge, blue-grey beneath the next
    // thread. In close view the filament faces have their own tiny glints.
    float time0=t-3964.;
    float edge=1.-sat(dot(Nf,V));
    float dry=lace(p.xy*vec2(37.11,32.17)+.327*coords);
    float nap=lace(coords*vec2(79.1,137.7)+.13*dry);
    float skin=lace(coords*vec2(127.,451.4));
    float crease=strokes.r+.461*strokes.g-.26+.174*nap;
    float frost=strokes.b-.5+.14*dry;
    float exposed=smoothstep(-.097,.079,p.z);
    float high=smoothstep(.031,.131,p.z);
    float cut=sat(dot(Nf,key));
    float fibre=kind>3.5?1.:.0;
    float skin0=kind>2.5?1.:.0;
    float hair=pow(edge,1.52);
    float glaze=gauss((dot(reflect(-V,Nf),key)-.841)/.23);
    float sheen=gauss((dot(Nf,key)-.141)/.319);
    vec3 wax=mix(vec3(.431,.261,.139),vec3(.971,.823,.608),sat(.494+.131*nap+.241*dry+.22*frost+.17*exposed+.216*fibre));
    wax*=1.+.277*crease+.134*skin+.216*nap+.104*dry;
    vec3 ash=vec3(.411,.589,.819);
    vec3 amber=vec3(1.187,.819,.496);
    vec3 white=vec3(1.091,.971,.81);
    float inward=(1.-high)*(.174+.367*(1.-exposed));
    float curl=gauss((p.z-.101)/.041)*.196;
    float crack=1.-.841*shade;
    float fleck=.291+.409*pow(hair,1.71)+.191*glaze;
    float transmit=pow(sat(dot(-V,key)),2.4);
    float split=(.87+.129*dry+.121*nap+.114*frost);
    float longEdge=sat((-Nf.x+.431*Nf.y+.176*Nf.z)*.71+.273);
    float kink=.141*lace(p.xy*vec2(103.,18.2)+.971*strokes.a);
    vec3 base=wax*(.106*ash+.077*amber*longEdge+.081*white*high);
    base*=.433+.517*exposed+.211*high+.141*skin0;
    base+=wax*.063*(1.-shade)*split;
    base+=white*(.083+.121*exposed)*hair*crack;
    base+=wax*amber*(.88*cut+.33*sheen*hair+.31*glaze)*crack;
    base+=amber*(.201+.783*hair+.884*glaze)*(.247+.953*fibre+.37*curl)*(.186+.85*longEdge)*crack;
    base+=wax*amber*(kink+.341+ .174*fibre)*(.27+.81*high)*transmit*crack;
    float lift=kind>4.5?1.41:1.;
    if(kind>4.5){
        float st=coords.y*1.79+.217*cos(coords.x*117.43)+.043*sin(637.*coords.x);
        float wisp=comb(st+.046*dry+.171*lace(vec2(coords.x*87.,coords.y*3.)));
        float gleam=comb(st*4.67+.071*dry);
        float speck0=lace(vec2(coords.x*104.,coords.y*8.31));
        float roll=pow(sat(1.-abs(dot(Nf,V))),1.83);
        base*=.966+.184*wisp+.092*gleam+.167*speck0+.091*skin;
        base+=vec3(1.07,.963,.843)*(.107+.389*roll)*(.546+.231*glaze+.419*cut)*(.917+.131*wisp);
        base+=vec3(.411,.236,.093)*(.71+.197*speck0+.174*gleam)*(.321+.679*longEdge);
        // The close surfaces interrupt the backlight as the filament
        // emerges between two neighbouring yarns. Hold a darker foot
        // right to the occluding edge of the compressed crossing.
        float room=smoothstep(-.061,-.041,p.x)*(1.-smoothstep(.036,.061,p.y));
        base*=vec3(1.156,1.017,.797)*(.043+.957*room);
        base+=vec3(.031,.024,.017)*(1.-room)*(.91+.121*speck0);
    }else if(kind<3.6){
        float bias=kind<2.?coords.x*37.17-coords.y*3.691:coords.y*863.11-coords.x*11.13;
        float distance0=kind<2.?coords.y*13.49:coords.x*78.23;
        float grain0=lace(vec2(bias*.179,distance0*.117));
        float hatch=comb(bias+.167*grain0+.141*sin(.273*distance0));
        float tuft=comb(3.318*bias+.21*grain0+.017*sin(distance0));
        base*=1.+.161*hatch+.113*tuft+.174*grain0;
    }
    base*=lift*(1.-inward)*(.79+.26*split);
    float heldLight=smoothstep(4021.,4056.,t);
    base*=mix(1.,kind>4.5?1.29:.513,heldLight);
    float far0=smoothstep(4041.,4071.,t);
    float away=smoothstep(4121.,4208.,t);
    float gate=smoothstep(.008,.12,length(p.xy));
    float w=(1.-.856*far0)*(1.-.839*away);
    vec3 rim=vec3(.026,.263,.972)*(.011+.109*hair+.086*glaze)*(.276+fibre*.749)*far0*(1.-away);
    rim*=(1.-smoothstep(.11,.893,abs(p.x)*6.1+abs(p.y)*3.98));
    // Let the last thread sink into shadow before the amber catches.
    float shadeEdge=1.-smoothstep(4181.,4205.7,t);
    return (base*w+rim)*shadeEdge*shadeEdge;
}
// @fabric
    float maturing=1.-.973*smoothstep(4037.,4156.,windowX-max(.0,floor(windowX/2639.)-1.)*2639.);
    float lam=.73,tau=.37,ib=.29,self=.127*maturing,curl=.317*pow(1.-nv,2.)*maturing,hair=.21*maturing;
// @base
    float off0=floor(windowX/2639.)-1.;
    float frame=windowX-max(.0,off0)*2639.;
    float pull=off0==1.?.0:1.;
    float noon=sat(dot(light,n));
    float dim=mat==12||P.z<-.53?.0:maskShadow(.000036+.00011*(1.-noon));
    vec3 sun=vec3(.0),fill=vec3(.0);
    if(mat==1){
// @finish
        vec4 hue=mix(vec4(.0,.47,.127,.0),vec4(ink,pigment),pull);
        if(P.z<-.53){
            fill=blueGlobe(n,v,nv,hue.r,hue.gba,frame,uv,1.);
        }else{
            fill=card(P,n,v,light,uv,hue,frame,1.,dim);
        }
    }else if(mat==12){
        bool faint=uv.x>17.;
        float h=length(uv-vec2(faint?32.:.0,.0));
        float spot=.853*gauss(h/.741)+.043*gauss(h/2.12)+.53*gauss(h/.343);
        fill=mix(vec3(.671,.851,1.32),vec3(1.146,.926,.664),smoothstep(4176.,4219.,frame))*spot*smoothstep(4079.,4167.,frame);
        if(faint)fill*=1.-smoothstep(4176.,4205.,frame);
    }else{
        fill=card(P,n,v,light,uv,vec4(.09,.482,.631,.557),frame,float(mat),dim);
    }
