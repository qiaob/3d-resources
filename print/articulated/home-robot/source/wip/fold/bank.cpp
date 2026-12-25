// many simulated pinches with random friction, stiffness and height error: how many layers come up
#include "strip.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
int main(int c,char**v){ double force=atof(v[1]),szz=atof(v[2]); int K=atoi(v[3]); int part=atoi(v[4]); double lip=.003; bool nail=c>5&&atoi(v[5]); int fsel=c>6?atoi(v[6]):-1; std::mt19937 g(100+part); auto U=[&](double a,double b){return std::uniform_real_distribution<>(a,b)(g);}; auto Z=[&](double s){return std::normal_distribution<>(0,s)(g);};
 struct Fab{const char*n;double rho,B0,B1,t;}; Fab fabs[]={{"jersey",.16,.65e-6,5e-6,.0012},{"terry",.42,10e-6,40e-6,.003},{"denim",.38,20e-6,70e-6,.0012}};
 for(int f=0;f<3;f++)if(fsel<0||f==fsel)for(double in:{.012,.004,.024,.045})for(int L:{1,2,4,6,8,12}){ if(f==1&&(L>6))continue; if(f==2&&(L==1||L==6))continue; if(f==0&&L==6)continue; for(int k=0;k<K;k++){StripIn p;p.layers=L;p.rho=fabs[f].rho*U(.85,1.15);p.B=U(fabs[f].B0,fabs[f].B1);p.t=fabs[f].t;p.muT=U(.2,.5);p.muC=U(.3,.7);p.muP=U(.4,.8);p.force=force;p.lip=lip;p.nail=nail;p.thumbOnly=c>5&&atoi(v[5])==2;p.muN=U(.2,.4); double off=in+Z(.004); for(int l=0;l<L;l++)p.insets.push_back(off+(l?Z(.003):0)); p.zcmd=-.003+Z(szz); auto o=strip(p); printf("%d %.3f %d %.3f %.3f %.3f %.5f %d\n",f,in,L,p.muT,p.muC,p.muP,p.zcmd,o.caught);} fflush(stdout);} }
