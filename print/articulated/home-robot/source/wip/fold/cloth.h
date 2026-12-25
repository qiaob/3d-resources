// Position-based cloth (small steps) with bending, friction, self contact and force-limited pinches. SI units, z up.
#pragma once
#include <vector>
#include <array>
#include <cmath>
#include <algorithm>
#include <unordered_map>
#include <functional>
#include <random>
#include <cstdio>
#include <cstdint>
struct V3{double x=0,y=0,z=0; V3 operator+(V3 o)const{return{x+o.x,y+o.y,z+o.z};} V3 operator-(V3 o)const{return{x-o.x,y-o.y,z-o.z};} V3 operator*(double s)const{return{x*s,y*s,z*s};} double dot(V3 o)const{return x*o.x+y*o.y+z*o.z;} V3 cross(V3 o)const{return{y*o.z-z*o.y,z*o.x-x*o.z,x*o.y-y*o.x};} double len()const{return std::sqrt(dot(*this));}};
inline V3&operator+=(V3&a,V3 b){a.x+=b.x;a.y+=b.y;a.z+=b.z;return a;}
struct Pin{int v[3];double b[3];int hand;V3 off;double load=0; V3 F;};
struct Edge{int a,b;double L,k;};
struct Bend{int a,b,c;double k;};
struct Con{int v,t;int8_t s;};
struct Cloth{
  double h=.03,T=.0015,rho=.16,B=5e-6; double muT=.35,muC=.45;
  double H=.75,edgeY=.19,depth=.8,halfW=.8; bool table=true;
  std::vector<V3> x,p,v; std::vector<double> m,A; std::vector<Edge> e; std::vector<Bend> bd; std::vector<std::array<int,3>> tri; std::vector<std::vector<int>> cells; std::vector<Con> con; std::vector<std::vector<Con>> old;
  std::vector<V3> rest; std::vector<int> comp; std::vector<int> layerOf;
  std::vector<Pin> pins; V3 hand[4],handv[2]; double hold[4]={8,8,60,60}; struct Panel{bool on=false;char ax='x';double at=0;int side=1;double w=.26,lo=0,hi=0,th=0,thT=0;}pan; bool slipped[2]={false,false}; double peak[2]={0,0};
  double press[2]={0,0}; double pressScale=1; double dt=1./900; int iters=3; double extraDamp=0; int sub=0; int rfc=0; double time=0; std::vector<int> head,nxt; 
  void add(V3 q){x.push_back(q);p.push_back(q);v.push_back({});m.push_back(0);A.push_back(0);rest.push_back(q);comp.push_back(0);}
  void finish(double Et,double Gt){ // edges etc. from triangles are made by the garment builder
    for(size_t i=0;i<x.size();i++)m[i]=std::max(A[i],1e-6)*rho; (void)Et;(void)Gt; old.assign(x.size(),{}); }
  void refresh(){
    double cs=.045; const int M=1<<14; head.assign(M,-1); nxt.assign(tri.size(),-1);
    auto key=[&](int a,int b,int c){return ((a*73856093)^(b*19349663)^(c*83492791))&(M-1);};
    std::vector<V3> cen(tri.size()); std::vector<double> rad(tri.size());
    for(size_t t=0;t<tri.size();t++){auto&q=tri[t];V3 c=(x[q[0]]+x[q[1]]+x[q[2]])*(1/3.);cen[t]=c; rad[t]=std::max({(x[q[0]]-c).len(),(x[q[1]]-c).len(),(x[q[2]]-c).len()}); int k=key(floor(c.x/cs),floor(c.y/cs),floor(c.z/cs));nxt[t]=head[k];head[k]=t;}
    for(auto&o:old)o.clear(); for(auto&c:con)old[c.v].push_back(c); con.clear(); double mg=T+.006;
    for(size_t i=0;i<x.size();i++){ int a=floor(x[i].x/cs),b=floor(x[i].y/cs),c=floor(x[i].z/cs); int seen[27],ns=0;
      for(int da=-1;da<=1;da++)for(int db=-1;db<=1;db++)for(int dc=-1;dc<=1;dc++){ int k=key(a+da,b+db,c+dc); bool dup=false; for(int q=0;q<ns;q++)if(seen[q]==k)dup=true; if(dup)continue; seen[ns++]=k;
        for(int t=head[k];t>=0;t=nxt[t]){ V3 d=x[i]-cen[t]; double R=rad[t]+mg; if(d.dot(d)>R*R)continue; auto&q=tri[t]; if((int)i==q[0]||(int)i==q[1]||(int)i==q[2])continue;
          V3 n=(x[q[1]]-x[q[0]]).cross(x[q[2]]-x[q[0]]); double nl=n.len(); if(nl<1e-12)continue; double s=(x[i]-x[q[0]]).dot(n)/nl; if(std::fabs(s)>mg)continue; int8_t sg=s>=0?1:-1; if(std::fabs(s)<2*T)for(auto&o:old[i])if(o.t==t){sg=o.s;break;} con.push_back({(int)i,t,sg}); } } }
  }
  void substep(){
    if(sub==0||--rfc<=0){refresh(); double vm=1e-4; for(auto&q:v)vm=std::max(vm,q.dot(q)); rfc=std::clamp((int)(.006/(std::sqrt(vm)*dt)),5,25);} sub++; size_t N=x.size(); static std::vector<V3> f; f.assign(N,V3{});
    for(auto&b:bd){V3 d=x[b.a]-x[b.b]*2+x[b.c]; d=d*b.k; f[b.a]+=d*-1;f[b.c]+=d*-1;f[b.b]+=d*2;}
    for(auto&q:tri){V3 n=(x[q[1]]-x[q[0]]).cross(x[q[2]]-x[q[0]]); double l=n.len()+1e-12; V3 u=(v[q[0]]+v[q[1]]+v[q[2]])*(1/3.); double vn=u.dot(n)/l; double F=-.5*1.2*1.2*(l/2)*vn*std::fabs(vn); V3 g=n*(F/l/3); f[q[0]]+=g;f[q[1]]+=g;f[q[2]]+=g;}
    for(int h_=0;h_<2;h_++)if(press[h_]>0){ std::vector<int> in; for(size_t i=0;i<N;i++){double dx=x[i].x-hand[h_].x,dy=x[i].y-hand[h_].y; if(dx*dx+dy*dy<.04*.04&&x[i].z<hand[h_].z+.05)in.push_back(i);} for(int i:in){double F=pressScale*press[h_]/std::max<size_t>(in.size(),4); f[i].z-=F; V3 r=handv[h_]-v[i]; r.z=0; double rl=r.len(); if(rl>1e-6){double k=std::min(.5*F,m[i]*rl/dt*.2);f[i]+=r*(k/rl);} } }
    double damp=1-(.6+extraDamp)*dt;
    for(size_t i=0;i<N;i++){ V3 a=f[i]*(1/m[i]); double al=a.dot(a); if(al>160000)a=a*(400/std::sqrt(al)); a.z-=9.81; v[i]=(v[i]+a*dt)*damp; p[i]=x[i]; x[i]+=v[i]*dt; }
    static std::vector<double> im,ew; if(im.size()!=N||ew.size()!=e.size()||sub==1){im.resize(N);ew.resize(e.size());for(size_t i=0;i<N;i++)im[i]=1/m[i];for(size_t i=0;i<e.size();i++)ew[i]=1/(im[e[i].a]+im[e[i].b]+1/(e[i].k*dt*dt));}
    auto ed=[&](Edge&q){double w=ew[&q-e.data()];V3 d=x[q.b]-x[q.a]; double l=std::sqrt(d.dot(d)+1e-24); double s=(1-q.L/l)*w; double wa=s*im[q.a],wb=s*im[q.b]; x[q.a]+=d*wa; x[q.b]+=d*-wb;};
    for(int it=0;it<iters;it++){ if((sub+it)&1)for(auto&q:e)ed(q); else for(size_t i=e.size();i-->0;)ed(e[i]); }
    // pinches
    double ld[2]={0,0};
    for(auto&q:pins){V3 c=x[q.v[0]]*q.b[0]+x[q.v[1]]*q.b[1]+x[q.v[2]]*q.b[2]; V3 tg=hand[q.hand]+q.off; V3 d=tg-c; double w=0; for(int i=0;i<3;i++)w+=q.b[i]*q.b[i]/m[q.v[i]]; double l=d.len(); double mx=hold[q.hand]*1.5*w*dt*dt; if(l>mx)d=d*(mx/l); for(int i=0;i<3;i++)x[q.v[i]]+=d*(q.b[i]/m[q.v[i]]/w); V3 Fv=d*(1/w/dt/dt); q.F+=(Fv-q.F)*.03; q.load=q.F.len(); }
    {V3 s[4];for(auto&q:pins)s[q.hand]+=q.F; for(int k=0;k<2;k++)ld[k]=s[k].len();} 
    for(int k=0;k<2;k++){peak[k]=std::max(peak[k],ld[k]); if(ld[k]>hold[k]){ // the layer with most pull slides out
      int bi=-1;double bl=-1;for(size_t i=0;i<pins.size();i++)if(pins[i].hand==k&&pins[i].load>bl){bl=pins[i].load;bi=i;} if(bi>=0){pins.erase(pins.begin()+bi);slipped[k]=true;} }}
    // self contact
    for(auto&c:con){auto&q=tri[c.t]; V3 a=x[q[0]],e1=x[q[1]]-a,e2=x[q[2]]-a,r=x[c.v]-a; V3 n=e1.cross(e2); double nn=n.dot(n); if(nn<1e-16)continue; double b1=r.cross(e2).dot(n)/nn,b2=e1.cross(r).dot(n)/nn,b0=1-b1-b2; if(b0<-.02||b1<-.02||b2<-.02)continue; double nl=std::sqrt(nn); n=n*(c.s/nl); double d=r.dot(n); double C=T-d; if(C<=0||d<-3*T)continue; C=std::min(C,.0015);
      double w0=im[c.v],w1=im[q[0]],w2=im[q[1]],w3=im[q[2]]; double W=w0+b0*b0*w1+b1*b1*w2+b2*b2*w3; double l=C/W; 
      x[c.v]+=n*(l*w0); x[q[0]]+=n*(-l*b0*w1);x[q[1]]+=n*(-l*b1*w2);x[q[2]]+=n*(-l*b2*w3);
      V3 u=(x[c.v]-p[c.v])-((x[q[0]]-p[q[0]])*b0+(x[q[1]]-p[q[1]])*b1+(x[q[2]]-p[q[2]])*b2); u=u-n*u.dot(n); double ul=u.len(); if(ul>1e-12){double s=std::min(1.,muC*C/ul)/W; x[c.v]+=u*(-s*w0); x[q[0]]+=u*(s*b0*w1);x[q[1]]+=u*(s*b1*w2);x[q[2]]+=u*(s*b2*w3);} }
    // one hinged panel of a folding board: a plate turning about its hinge, cloth stays on its upper face, with friction
    if(pan.on){ double dth=pan.thT-pan.th; pan.th=pan.thT; double cs=cos(pan.th),sn=sin(pan.th); bool ax=pan.ax=='x'; for(size_t i=0;i<N;i++){ V3&q=x[i]; double co=ax?q.x:q.y,pe=ax?q.y:q.x; if(pe<pan.lo||pe>pan.hi)continue; double u=pan.side*(co-pan.at),z=q.z-H; double a=u*cs+z*sn,s=-u*sn+z*cs; if(a<0||a>pan.w||s>T/2||s<-.03)continue; double C=T/2-s; double du=-sn*C,dz=cs*C; if(ax)q.x+=pan.side*du;else q.y+=pan.side*du; q.z+=dz;
      double mu_=ax?q.x-p[i].x:q.y-p[i].y,mp=ax?q.y-p[i].y:q.x-p[i].x,mz=q.z-p[i].z; double ta=pan.side*mu_*cs+mz*sn; (void)dth; double l=std::sqrt(ta*ta+mp*mp); if(l>1e-12){double k=std::min(1.,muT*C/l); double g=-ta*k; if(ax){q.x+=pan.side*g*cs;q.y-=mp*k;}else{q.y+=pan.side*g*cs;q.x-=mp*k;} q.z+=g*sn;} } }
    // table and floor
    double r=T/2; for(size_t i=0;i<N;i++){ V3&q=x[i]; double top=0; if(table&&q.y>edgeY&&q.y<edgeY+depth&&std::fabs(q.x)<halfW){ if(q.z>H-.03)top=H; else q.y=q.y>edgeY+depth*.5?edgeY+depth:edgeY; }
      double c=top+r-q.z; if(c>0){q.z+=c; double dx=q.x-p[i].x,dy=q.y-p[i].y,l=std::sqrt(dx*dx+dy*dy); if(l>1e-12){double s=std::min(1.,muT*c/l);q.x-=dx*s;q.y-=dy*s;}} }
    for(size_t i=0;i<N;i++){v[i]=(x[i]-p[i])*(1/dt); double l=v[i].len(); if(l>4)v[i]=v[i]*(4/l);} time+=dt; }
  void settle(double s){int n=s/dt;for(int i=0;i<n;i++)substep();}
};
struct Fabric{const char*name;double rho,B0,B1,T,Et,Gt;};
struct Garment{Cloth c; double W,L; std::vector<V3> flat; int layers;};
// cells(i,j) true where there is cloth; open(side) tells whether a boundary is open. Layout x = x0+i*h, y=y0+j*h
inline void build(Cloth&c,int nx,int ny,double hx,double hy,double x0,double y0,std::function<bool(int,int)> cell,std::function<bool(double,double,int)> open,bool two,double Et,double Gt,int comp){
  auto has=[&](int i,int j){return i>=0&&j>=0&&i<nx&&j<ny&&cell(i,j);}; std::vector<int> id[2]; int base=c.x.size();
  auto at=[&](int i,int j){return j*(nx+1)+i;}; for(int l=0;l<2;l++)id[l].assign((nx+1)*(ny+1),-1);
  for(int l=0;l<(two?2:1);l++)for(int j=0;j<=ny;j++)for(int i=0;i<=nx;i++){ bool a=has(i-1,j-1),b=has(i,j-1),d=has(i-1,j),e=has(i,j); if(!(a||b||d||e))continue; bool bnd=!(a&&b&&d&&e); double X=x0+i*hx,Y=y0+j*hy;
    if(l==1&&bnd){ // closed seam: shared vertex
      bool op=true; // open only if every missing side here is an open end
      if(!a&&!b&&!(open(X,Y,2)))op=false; if(!d&&!e&&!(open(X,Y,3)))op=false; if(!a&&!d&&!(open(X,Y,0)))op=false; if(!b&&!e&&!(open(X,Y,1)))op=false; if((a+b+d+e)==3)op=false; if(!op){id[1][at(i,j)]=id[0][at(i,j)];continue;} }
    id[l][at(i,j)]=c.x.size(); c.add({X,Y,(l?1.5:.5)*c.T}); c.comp.back()=comp; }
  auto lay=[&](int l){ auto&I=id[l]; for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)if(has(i,j)){int a=I[at(i,j)],b=I[at(i+1,j)],d=I[at(i,j+1)],e=I[at(i+1,j+1)]; for(int q:{a,b,d,e})c.A[q]+=hx*hy/4; if((i+j)&1){c.tri.push_back({a,b,e});c.tri.push_back({a,e,d});}else{c.tri.push_back({a,b,d});c.tri.push_back({b,e,d});} double D=std::hypot(hx,hy); c.e.push_back({a,e,D,Gt});c.e.push_back({b,d,D,Gt});}
    auto E=[&](int a,int b,double L){c.e.push_back({a,b,L,Et});};
    for(int j=0;j<=ny;j++)for(int i=0;i<=nx;i++){ if(i<nx&&(has(i,j)||has(i,j-1)))E(I[at(i,j)],I[at(i+1,j)],hx); if(j<ny&&(has(i,j)||has(i-1,j)))E(I[at(i,j)],I[at(i,j+1)],hy);
      auto kb=[&](double hh,double ww){return c.B*ww/(hh*hh*hh);}; if(i>0&&i<nx&&(has(i-1,j)||has(i-1,j-1))&&(has(i,j)||has(i,j-1)))c.bd.push_back({I[at(i-1,j)],I[at(i,j)],I[at(i+1,j)],kb(hx,hy)}); if(j>0&&j<ny&&(has(i,j-1)||has(i-1,j-1))&&(has(i,j)||has(i-1,j)))c.bd.push_back({I[at(i,j-1)],I[at(i,j)],I[at(i,j+1)],kb(hy,hx)}); } };
  lay(0); if(two)lay(1); (void)base; }
