// The saved design's arm: shoulder, spread, upper tubes, elbow, fore tubes, wrist. Joint angles in radians, tubes in m.
#pragma once
#include "cloth.h"
struct Arm{ int s; // +1 = r_ (model x +99), -1 = l_
  double q[6]={-.6,0,.03,.6,.03,-.6}; double grip=0; bool k3=false; void setK3(){k3=true;lo[1]=-45*D;hi[3]=162*D;}
  static constexpr double D=M_PI/180; double lo[6]={-190*D,-20*D,0,0,0,-80*D},hi[6]={120*D,90*D,.098,158*D,.098,80*D};
  struct P{V3 sh,hinge,elb,wri,tcp,dir;};
  P fk(const double*a,double hs)const{ double cp=cos(a[0]),sp=sin(a[0]),cs=cos(a[1]),ss=sin(a[1])*s; V3 S{s*.099,-.060,hs};
    auto w=[&](double l,double b){V3 v{l*ss,-l*cs-.042,b}; V3 r{v.x,v.y*cp+v.z*sp,-v.y*sp+v.z*cp}; r=r+S; return V3{-r.x,-r.y,r.z};};
    double A=.166+3*a[2]+.025,B=.022; double e=a[3],w2=a[3]+a[5]; double F=.189+3*a[4]+(k3?.035:0); auto rot=[&](double l,double b,double t){return std::pair<double,double>{l*cos(t)-b*sin(t),l*sin(t)+b*cos(t)};};
    auto f=rot(F,-.018,e); double Wa=A+f.first,Wb=B+f.second; double Lh=.141-.058*(1-cos(grip)); auto h=rot(Lh,0,w2); P o; o.sh={-S.x,-S.y,S.z}; o.hinge=w(0,0); o.elb=w(A,B); o.wri=w(Wa,Wb); o.tcp=w(Wa+h.first,Wb+h.second); o.dir=(o.tcp-o.wri)*(1/(o.tcp-o.wri).len()); return o;}
};
struct Env{double H,edgeY,depth;double psi=0;};
inline V3 rotz(V3 a,double t){double c=cos(t),s=sin(t);return{a.x*c-a.y*s,a.x*s+a.y*c,a.z};}
inline Arm::P world(Arm::P p,double t){if(t==0)return p;p.sh=rotz(p.sh,t);p.hinge=rotz(p.hinge,t);p.elb=rotz(p.elb,t);p.wri=rotz(p.wri,t);p.tcp=rotz(p.tcp,t);p.dir=rotz(p.dir,t);return p;}
inline double armCost(const Arm&A,const double*q,double hs,V3 tg,int down,const Env&E,double*r,int&nr){ auto p=world(A.fk(q,hs),E.psi); nr=0; auto R=[&](double v){r[nr++]=v;}; V3 d=p.tcp-tg; R(d.x/.002);R(d.y/.002);R(d.z/.002);
  double c=down?-p.dir.z:1; double lim=cos(20*Arm::D); R(down==1?std::max(0.,lim-c)*18:down==2?std::max(0.,std::fabs(p.dir.y)-.5)*18:0);
  auto pt=[&](V3 a,double rad){ double v=0; if(a.y>E.edgeY-.02&&a.y<E.edgeY+E.depth)v=std::max(0.,E.H+rad-a.z); R(a.z>E.H-.4?v/.004:0); }; pt(p.elb,.035);pt((p.elb+p.wri)*.5,.03);pt(p.wri,.022);pt((p.hinge+p.elb)*.5,.035);
  auto bd=[&](V3 a){double rr=std::hypot(a.x,a.y);R(a.z<hs+.06?std::max(0.,.125-rr)/.004:0);}; bd(p.elb);bd(p.wri);bd((p.elb+p.wri)*.5);bd(p.tcp);
  if(A.k3){double u=std::clamp((q[0]/Arm::D+55)/25,0.,1.); R(std::max(0.,-q[1]/Arm::D-20-25*u)*2);} R(q[1]*.15);R((q[2]-q[4])*2);R(q[5]*.1); double s=0;for(int i=0;i<nr;i++)s+=r[i]*r[i]; return s;}
inline double solveArm(Arm&A,double hs,V3 tg,int down,const Env&E,int iters=25){ double r0[24],r1[24];int n; double c=armCost(A,A.q,hs,tg,down,E,r0,n); double lam=1e-2; for(int it=0;it<iters;it++){ double J[24][6]; for(int k=0;k<6;k++){double q[6];std::copy(A.q,A.q+6,q);double h=(k==2||k==4)?1e-5:1e-4; if(q[k]+h>A.hi[k])h=-h; q[k]+=h;int m;armCost(A,q,hs,tg,down,E,r1,m);for(int i=0;i<n;i++)J[i][k]=(r1[i]-r0[i])/h;}
    double sc[6]={1,1,.1,1,.1,1}; double M[6][7]; for(int a=0;a<6;a++){for(int b=0;b<6;b++){double s=0;for(int i=0;i<n;i++)s+=J[i][a]*J[i][b]*sc[a]*sc[b];M[a][b]=s;} double g=0;for(int i=0;i<n;i++)g+=J[i][a]*sc[a]*r0[i];M[a][6]=-g;}
    for(int a=0;a<6;a++)M[a][a]+=lam*(M[a][a]+1); for(int a=0;a<6;a++){int pv=a;for(int b=a+1;b<6;b++)if(fabs(M[b][a])>fabs(M[pv][a]))pv=b;for(int k=0;k<7;k++)std::swap(M[a][k],M[pv][k]);double d=M[a][a];if(fabs(d)<1e-12)d=1e-12;for(int k=0;k<7;k++)M[a][k]/=d;for(int b=0;b<6;b++)if(b!=a){double f=M[b][a];for(int k=0;k<7;k++)M[b][k]-=f*M[a][k];}}
    double q[6];for(int k=0;k<6;k++)q[k]=std::clamp(A.q[k]+std::clamp(M[k][6]*sc[k],-.5*(sc[k]<1?.1:1),.5*(sc[k]<1?.1:1)),A.lo[k],A.hi[k]); int m;double c1=armCost(A,q,hs,tg,down,E,r1,m); if(c1<c){bool done=c-c1<1e-4*c;std::copy(q,q+6,A.q);std::copy(r1,r1+n,r0);c=c1;lam*=.3;if(done)break;}else{lam*=5;if(lam>1e6)break;} } return c;}
inline double solveArmMulti(Arm&A,double hs,V3 tg,int down,const Env&E){ Arm best=A;double bc=solveArm(best,hs,tg,down,E); if(bc<4){A=best;return bc;} static const double st[7][6]={{-1.2,.2,.03,1.2,.03,-1.2},{0,.3,.03,.1,.03,-1.3},{-.5,.3,.05,0,.05,-.6},{-1.5,.5,.0,2.2,.0,-1.3},{.6,.2,.05,.4,.05,-.3},{-.9,1.0,.03,.8,.03,-1},{.9,.3,.0,1.6,.0,.3}}; for(auto&q:st){Arm t=A;std::copy(q,q+6,t.q);double c=solveArm(t,hs,tg,down,E,40);if(c<bc){bc=c;best=t;}if(bc<2)break;} A=best;return bc;}
inline double segDist(V3 p1,V3 q1,V3 p2,V3 q2){ double best=9; for(int i=0;i<=6;i++){V3 a=p1+(q1-p1)*(i/6.); V3 d=q2-p2; double t=std::clamp((a-p2).dot(d)/(d.dot(d)+1e-12),0.,1.); best=std::min(best,(a-(p2+d*t)).len());} return best;}
