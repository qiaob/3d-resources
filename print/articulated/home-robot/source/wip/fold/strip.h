// 2D cross-section of the finger tips pinching a stack of cloth on a table. SI units.
#pragma once
#include <vector>
#include <array>
#include <cmath>
#include <random>
#include <algorithm>
struct StripIn{ int layers=2; double rho=.16,B=5e-6,t=.0015; double muT=.3,muC=.45,muP=.6; double gap=.046; double inset=.03; // distance from pinch centre to the cloth's edge (+x side)
  double zcmd=-.003; double karm=1000; double force=6.5; double w=.026; double lip=.003; bool under=false; std::vector<double> insets; double speed=.06; double sink=0; bool nail=false; bool thumbOnly=false; double muN=.3;};
struct StripOut{ int caught=0; double grip=0; double drag=0; double tipz=0; double maxF=0;};
inline StripOut strip(const StripIn&p,std::vector<std::vector<double>>*rec=nullptr){
  const double ds=.004, dt=2.5e-4, g=9.81; int L=p.layers; int n=36; int N=n*L; double r=p.t/2;
  std::vector<double> x(N),z(N),vx(N,0),vz(N,0),px(N),pz(N),fx(N),fz(N);
  for(int l=0;l<L;l++){ double e=p.insets.size()>(size_t)l?p.insets[l]:p.inset; for(int i=0;i<n;i++){int k=l*n+i; x[k]=e-(n-1-i)*ds; z[k]=r+(L-1-l)*p.t*1.02+1e-5*((i*7+l*3)%5);} } // layer 0 = top
  double m=p.rho*p.w*ds, kb=p.B*p.w/(ds*ds*ds); kb=std::min(kb,.18*m/(dt*dt)/4);
  double gp=p.gap, tz=p.under?r*0+0.0002:(L*p.t+.004), base=0; int phase=0; double tim=0,F=0,Favg=0,Fz=0,Fzavg=0; StripOut o; double tl=0,liftz=0;
  std::vector<std::pair<int,int>> nb; int steps=0; double tend=3.0; double closeT=0;
  const double nailH_=p.nail?.006:0; double nailH=nailH_,lipTop=nailH+.004,back=0; bool nl=p.nail; // K1: nail only on the +x side (the thumb, which goes under the hem), 1 mm behind the lip
  auto sideSet=[&](double s){ if(!p.thumbOnly)return; nl=s>0; nailH=nl?.006:0; lipTop=nailH+.004; back=nl?.001:0; }; auto lift=[&](double s,double gap_){ return p.thumbOnly&&s<0?.006*std::max(0.,1-gap_/.046):0.; };
  auto inn=[&](double hz){return hz<nailH&&back>0?back:.0025*std::clamp((hz-lipTop)/.003,0.,1.);}; auto out=[&](double hz){ if(hz<nailH)return back+.0006; double q=hz-nailH; return (nl?.002:p.lip)+(nl?.0055/.016:.0045/.005)*std::clamp(q,0.,nl?.016:.005);};
  std::vector<std::array<double,3>> fp; for(double q:{0.0001,.0015,.003,.0045,.006,.008,.010,.013,.017,.022,.030})fp.push_back({q,0,0}); fp.push_back({0.0001,1,0}); std::vector<std::pair<int,int>> fc;
  while(tim<tend){
    if(steps%8==0){ fc.clear(); for(int sd=0;sd<2;sd++)for(size_t q=0;q<fp.size();q++){double hz=fp[q][0];sideSet(sd?1:-1);double X=(sd?1:-1)*(gp/2+(fp[q][1]?out(hz):inn(hz))),Zz=tz+hz+lift(sd?1:-1,gp); for(int b=0;b<N;b++){if(b%n==n-1)continue;double cx=(x[b]+x[b+1])/2-X,cz=(z[b]+z[b+1])/2-Zz;if(cx*cx+cz*cz<.0055*.0055)fc.push_back({sd*100+(int)q,b});}} nb.clear(); static thread_local std::vector<int> ord; ord.resize(N); for(int a=0;a<N;a++)ord[a]=a; std::sort(ord.begin(),ord.end(),[&](int a,int b){return x[a]<x[b];}); double R=ds/2+p.t+.003; size_t lo=0; for(int ia=0;ia<N;ia++){int a=ord[ia]; while(x[ord[lo]]<x[a]-R-ds)lo++; for(size_t ib=lo;ib<(size_t)N&&x[ord[ib]]<x[a]+R+ds;ib++){int b=ord[ib]; if(b%n==n-1)continue; if(a==b||a==b+1)continue; if(a/n==b/n&&std::abs(a-b)<3)continue; double cx=(x[b]+x[b+1])/2-x[a],cz=(z[b]+z[b+1])/2-z[a]; if(cx*cx+cz*cz<R*R)nb.push_back({a,b}); } } }
    steps++; tim+=dt;
    // finger motion
    double zc;
    if(phase==0){ zc=p.zcmd; tz+=std::clamp((p.karm*(zc-tz)+Fzavg)/30.0,-.08,.08)*dt; if(tz<0)tz=0; if(tim>.35){phase=1;} }
    else if(phase==1){ zc=p.zcmd; tz+=std::clamp((p.karm*(zc-tz)+Fzavg)/30.0,-.08,.08)*dt; if(tz<0)tz=0; if(Favg<p.force) gp-=p.speed*dt; closeT+=dt; if(gp<p.t*.7)gp=p.t*.7; if((Favg>=p.force*.95||gp<=p.t*.71)&&closeT>.1){tl+=dt; if(tl>.12){phase=2; tl=0; o.tipz=tz; o.grip=gp;}} else tl=0; if(closeT>1.2){phase=2;tl=0;o.tipz=tz;o.grip=gp;} }
    else { tz+=.12*dt; tl+=dt; if(Favg<p.force&&gp>p.t*.7)gp-=p.speed*dt; else if(Favg>p.force*1.3) gp+=.01*dt; if(tl>.6)break; }
    for(int k=0;k<N;k++){fx[k]=0;fz[k]=-m*g;}
    for(int l=0;l<L;l++)for(int i=1;i<n-1;i++){int k=l*n+i; double dx=x[k-1]-2*x[k]+x[k+1],dz=z[k-1]-2*z[k]+z[k+1]; fx[k-1]-=kb*dx;fx[k+1]-=kb*dx;fx[k]+=2*kb*dx;fz[k-1]-=kb*dz;fz[k+1]-=kb*dz;fz[k]+=2*kb*dz;}
    for(int k=0;k<N;k++){ vx[k]+=fx[k]/m*dt; vz[k]+=fz[k]/m*dt; vx[k]*=.999; vz[k]*=.999; px[k]=x[k];pz[k]=z[k]; x[k]+=vx[k]*dt; z[k]+=vz[k]*dt; }
    // the far end is held by the rest of the garment through friction only (free)
    F=0;Fz=0; double gpv=(phase==1&&Favg<p.force)?-p.speed:0, tzv=(phase==2)?.12:0;
    for(int it=0;it<3;it++){
      for(int l=0;l<L;l++)for(int q=0;q<n-1;q++){int k=l*n+((it&1)?n-2-q:q); double dx=x[k+1]-x[k],dz=z[k+1]-z[k]; double d=std::sqrt(dx*dx+dz*dz)+1e-12; double c=(d-ds)/d*.5; x[k]+=dx*c;z[k]+=dz*c;x[k+1]-=dx*c;z[k+1]-=dz*c;}
      for(auto&q:nb){int a=q.first,b=q.second; double ex=x[b+1]-x[b],ez=z[b+1]-z[b]; double u=((x[a]-x[b])*ex+(z[a]-z[b])*ez)/(ex*ex+ez*ez+1e-18); u=std::clamp(u,0.,1.); double qx=x[b]+u*ex,qz=z[b]+u*ez; double dx=x[a]-qx,dz=z[a]-qz; double d2=dx*dx+dz*dz; if(d2>=p.t*p.t)continue; 
        double ox=pz.size()?px[a]-(px[b]+u*(px[b+1]-px[b])):0, oz=pz[a]-(pz[b]+u*(pz[b+1]-pz[b])); double d=std::sqrt(d2)+1e-12; double nx=dx/d,nz=dz/d; if(nx*ox+nz*oz<0&&(ox*ox+oz*oz)>1e-12){nx=-nx;nz=-nz;d=-d;}
        double c=p.t-d; double wa=1,wb=(1-u)*(1-u)+u*u; double s=c/(wa+wb); x[a]+=s*nx;z[a]+=s*nz; x[b]-=s*(1-u)*nx;z[b]-=s*(1-u)*nz;x[b+1]-=s*u*nx;z[b+1]-=s*u*nz;
        // friction
        double rx=(x[a]-px[a])-((1-u)*(x[b]-px[b])+u*(x[b+1]-px[b+1])), rz=(z[a]-pz[a])-((1-u)*(z[b]-pz[b])+u*(z[b+1]-pz[b+1])); double tx=-nz,tz2=nx; double rt=rx*tx+rz*tz2; double ft=std::clamp(rt,-p.muC*c,p.muC*c)/(wa+wb); x[a]-=ft*tx;z[a]-=ft*tz2; x[b]+=ft*(1-u)*tx;z[b]+=ft*(1-u)*tz2;x[b+1]+=ft*u*tx;z[b+1]+=ft*u*tz2; }
      for(int k=0;k<N;k++){
        if(z[k]<r){double c=r-z[k]; z[k]=r; double rx=x[k]-px[k]; x[k]-=std::clamp(rx,-p.muT*c,p.muT*c);}
        for(int s=-1;s<=1;s+=2){ // rounded box: inner face at s*gp/2, lip wide, from tz up 40 mm; wider 5 mm up
          double tzs=tz+lift(s,gp); sideSet(s); double sx=s*x[k]; double hz=z[k]-tzs; double lo=gp/2+inn(hz); double hi=gp/2+out(std::max(hz,0.)); double mu=hz<nailH?p.muN:p.muP; double rr=r;
          double cx=std::clamp(sx,lo,hi), cz=std::clamp(z[k],tzs,tzs+.04); double dx=sx-cx,dz=z[k]-cz; double d=std::sqrt(dx*dx+dz*dz); double nx,nz,c;
          if(d>=rr)continue;
          if(d>1e-9){nx=dx/d;nz=dz/d;c=rr-d;} else { double a1=sx-lo,a2=hi-sx,a3=z[k]-tzs; if(a1<=a2&&a1<=a3){nx=-1;nz=0;c=a1+rr;} else if(a3<=a2){nx=0;nz=-1;c=a3+rr;} else {nx=1;nz=0;c=a2+rr;} }
          c=std::min(c,.0015); x[k]+=s*nx*c; z[k]+=nz*c; double f=c*m/(dt*dt); if(nx<0)F+=.5*f*(-nx); if(nz<0)Fz+=f*(-nz);
          double rx=(x[k]-px[k])-s*gpv*dt*.5, rz=(z[k]-pz[k])-tzv*dt; double tx=-nz*s,tzz=nx; double rt=rx*tx+rz*tzz; double ft=std::clamp(rt,-mu*c,mu*c); x[k]-=ft*tx; z[k]-=ft*tzz; }
      }
      for(auto&q:fc){int sd=q.first/100,i=q.first%100,b=q.second;double sg=sd?1:-1,hz=fp[i][0];sideSet(sg);double X=sg*(gp/2+(fp[i][1]?out(hz):inn(hz))),Zz=tz+hz+lift(sg,gp);double ex=x[b+1]-x[b],ez=z[b+1]-z[b];double u=std::clamp(((X-x[b])*ex+(Zz-z[b])*ez)/(ex*ex+ez*ez+1e-18),0.,1.);double dx=x[b]+u*ex-X,dz=z[b]+u*ez-Zz;double d=std::sqrt(dx*dx+dz*dz)+1e-12;if(d>=r)continue;double nx=dx/d,nz=dz/d;double c=r-d;double W=(1-u)*(1-u)+u*u;double s=c/W;x[b]+=s*(1-u)*nx;z[b]+=s*(1-u)*nz;x[b+1]+=s*u*nx;z[b+1]+=s*u*nz;double f=s*m/(dt*dt);if(nx*sg<0)F+=.5*f*std::fabs(nx);if(nz<0)Fz+=f*(-nz);double mu=hz<nailH?p.muN:p.muP;double rx=(1-u)*(x[b]-px[b])+u*(x[b+1]-px[b+1])-sg*gpv*dt*.5,rz=(1-u)*(z[b]-pz[b])+u*(z[b+1]-pz[b+1])-tzv*dt;double tx=-nz,tz2=nx;double rt=std::clamp(rx*tx+rz*tz2,-mu*c,mu*c)/W;x[b]-=rt*(1-u)*tx;z[b]-=rt*(1-u)*tz2;x[b+1]-=rt*u*tx;z[b+1]-=rt*u*tz2;}
    }
    Favg+=(F-Favg)*.03; Fzavg+=(Fz-Fzavg)*.03; o.maxF=std::max(o.maxF,Favg);
    for(int k=0;k<N;k++){vx[k]=std::clamp((x[k]-px[k])/dt,-2.,2.);vz[k]=std::clamp((z[k]-pz[k])/dt,-2.,2.);}
    if(rec&&steps%100==0){std::vector<double> f; f.push_back(gp);f.push_back(tz); for(int k=0;k<N;k++){f.push_back(x[k]);f.push_back(z[k]);} rec->push_back(f);}
  }
  // caught: a layer is held if some of it is between the tips well above the table
  for(int l=0;l<L;l++){double zm=0; for(int i=0;i<n;i++){int k=l*n+i; if(std::fabs(x[k])<.012) zm=std::max(zm,z[k]);} if(zm>tz-.002&&tz>.03){ if(l==o.caught)o.caught++; } }
  return o;}
