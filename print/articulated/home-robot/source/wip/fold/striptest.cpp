#include "strip.h"
#include <cstdio>
#include <cstdlib>
#include <chrono>
int main(int c,char**v){ std::mt19937 g(1); auto U=[&](double a,double b){return std::uniform_real_distribution<>(a,b)(g);}; auto Z=[&](double s){return std::normal_distribution<>(0,s)(g);};
 if(c>1){ StripIn p; p.layers=atoi(v[1]); p.inset=atof(v[2]); p.zcmd=atof(v[3]); std::vector<std::vector<double>> r; auto o=strip(p,&r); fprintf(stderr,"caught %d gap %.4f maxF %.2f tipz %.4f\n",o.caught,o.grip,o.maxF,o.tipz); for(auto&f:r){for(double q:f)printf("%.5f ",q);puts("");} return 0;}
 auto t0=std::chrono::steady_clock::now(); int runs=0; int K=20;
 struct Fab{const char*n;double rho,B0,B1,t;}; Fab fabs[]={{"jersey",.16,.65e-6,5e-6,.0012},{"terry",.42,10e-6,40e-6,.003},{"denim",.38,20e-6,70e-6,.0012}};
 for(auto&f:fabs)for(double in:{.045,.02,.008})for(int L:{1,2,4,8}){ int h[10]={0}; for(int k=0;k<K;k++){StripIn p;p.layers=L;p.rho=f.rho*U(.85,1.15);p.B=U(f.B0,f.B1);p.t=f.t;p.muT=U(.2,.5);p.muC=U(.3,.7);p.muP=U(.4,.8);p.inset=in+Z(.005);p.zcmd=-.003+Z(.003); auto o=strip(p);h[o.caught]++;runs++;} printf("%-7s inset %2.0f mm layers %d: none %2d all %2d  [",f.n,in*1000,L,h[0],h[L]);for(int i=0;i<=L;i++)printf("%d ",h[i]);puts("]");fflush(stdout);}
 fprintf(stderr,"%.3f s per pinch\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count()/runs);}
