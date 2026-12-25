import math
g=9.81;R=math.radians
def scr(F,d2,p,mu): 
    l=math.atan(p/math.pi/d2);r=math.atan(mu/math.cos(R(15)));return F*d2/2000*math.tan(l+r),math.degrees(l),math.degrees(r)
def sF(T,d2,p,mu): return T/scr(1,d2,p,mu)[0]
print('--- lift'); r=6.35/2/math.sin(R(18));mv=7.51;top=6.29+.11
print('chain wheel r %.2f mm; brake 3 N·m holds %.0f N; moving weight %.0f N; margin empty %.1f, 1 kg a hand %.1f, 3 kg a hand %.1f'%(r,3000/r,mv*g,3000/r/(mv*g),3000/r/((mv+2)*g),3000/r/((mv+6)*g)))
print('up cap 560 N -> net push on something above, no friction: %.0f N; down cap 60 + weight = %.0f N empty, %.0f with 1 kg a hand'%(560-mv*g,60+mv*g,60+(mv+2)*g))
st=[.1948,.1826,.1704,.1582,.146,.1338,.1216,.1094]
E=6.29*g*1.096+sum(m*g*.137*(i+1) for i,m in enumerate(st));print('drop energy whole column from +1096: %.0f J, +480 %.0f J, speed %.1f / %.1f m/s'%(E,E*480/1096,math.sqrt(2*g*1.096),math.sqrt(2*g*.48)))
print('stop after touch at 40 mm/s, 30 ms, 2 m/s2: %.1f mm; 50 ms spring brake 1 m/s2 %.1f'%(1.2+.0016/4*1000,2+.8))
print('--- leg press, stall 1.5 N·m')
def lever(q): # shaft turn q deg from drawn 0; pin at (-3.92,29.74); link 52; nut on line z=25 (press_front at z70, axle z45)
    a=math.atan2(29.74,-3.92)+R(q);y,z=30*math.cos(a),30*math.sin(a);dz=25-z;s=math.sqrt(52**2-dz**2);b=math.atan2(dz,s);# force along link, moment arm about axle
    fx,fz=math.cos(b),math.sin(b);return abs(y*fz-z*fx)/math.cos(b)
for q in(-45,-20,0,4.5,14.85,30): print(' shaft %6.1f deg: arm %.1f mm'%(q,lever(q)),end=';')
print()
for mu in(.08,.12,.15):
    F=sF(1.5,7.25,1.5,mu);T=F*lever(4.5)/1000;print('mu %.2f screw %.0f N, shaft %.0f N·m, foot corner(0.183 m) %.0f N, 110 deg(0.099 m) %.0f N, ahead(0.25) %.0f N; at 0.78 N·m corner %.0f N'%(mu,F,T,T/.183,T/.099,T/.25,T/.183*.52))
l=scr(1,7.25,1.5,.12);l2=scr(1,5.35,1,.12);print('lead angles %.2f, %.2f deg; self-lock needs mu over %.3f and %.3f'%(l[1],l2[1],math.tan(R(l[1]))*math.cos(R(15)),math.tan(R(l2[1]))*math.cos(R(15))))
print('--- leg swing 4 N·m:',{x:round(4000/x) for x in(50,115,200,230)},'cap 20 N at 115 =',20*.115,'N·m, at 50 mm %.0f N'%(2300/50))
print('--- elbow stall 4.9*4=19.6 N·m:',{x:round(19600/x) for x in(40,60,100,150)},'cap 25 N at 100 mm ->',{x:round(2500/x) for x in(40,60)})
print('--- wrist 9.8 N·m stall:',{x:round(9800/x) for x in(50,100,195)})
print('--- shoulder 26 slip:',{x:round(26000/x) for x in(60,100,166,300,594,946)})
print('--- sideways: stall 4.9*28*.46 = %.0f N·m; cap 14; '%(4.9*28*.46),{x:(round(14000/x),round(63100/x)) for x in(60,100,166,594)})
print('--- lengthening, clutch 300/100 N on screw -> hand 150/50 N; motor 0.4 N·m would give %.0f / %.0f N on screw; speed %.0f mm/s at the hand'%(sF(.4,7.25,1.5,.12),sF(.4,5.35,1,.12),1000/60*1.5*2))
print('--- grip: servo stall 4.9 -> %.0f N a side with limiter failed; 14 N step near the root 15 mm: %.0f N; 8 N: %.0f'%(4.9/.0065/2*10/58,14*58/15,8*58/15))
print('--- tracks, friction 0.5/0.8: %.0f / %.0f N'%(.5*24.5*g,.8*24.5*g))
print('--- edge. lead 42 mm; tips when CoM passes: 150+y_com-a/g*z')
com={'stowed':(7,111),'1 kg one hand short':(-44,171),'1 kg each short':(-91,185)}
for v in(.3,.6):
  for t in(.033,.06,.1):
    for a in(.1,.15,.2):
      d=1000*(v*t+v*v/2/(a*g));print('v %.1f t %3.0f ms a %.2fg stop %4.0f mm: past contact %4.0f; '%(v,t*1000,a,d,d-42),{k:('ok %.0f'%(150+c[0]-a*c[1]-d) if 150+c[0]-a*c[1]>d else 'FALLS') for k,c in com.items()})
print('max v with lead 42, 50 ms:',{a:round(max(v/1000 for v in range(1,900) if v*.05+v*v/2/(a*g)/1000<42),2) for a in(.1,.15,.2)})
print('lead needed at 0.6, 60 ms, 0.15 g: %.0f mm; at 0.1 g %.0f'%(36+360/2/.15/g,36+360/2/.1/g))
print('--- impact. rigid contact F=v*sqrt(k mu); values from memory of ISO/TS 15066 (adult)')
for n,m,k,lim in(('lower leg',75,60,'130 static/260 transient'),('hand',.6,75,'140/280'),('skull',4.4,150,'130, no transient allowed')):
    mu=1/(1/m+1/24.5);print(n,{v:round(v*math.sqrt(mu*k*1000)) for v in(.15,.3,.6)},lim)
print('KE',{v:round(.5*24.5*v*v,1) for v in(.3,.6)},'J; soft 5 mm more give at 0.3/0.6: mean force',[round(.5*24.5*v*v/.015) for v in(.3,.6)])
print('--- falling: ',{(m,h):(round(m*g*h,1),round(math.sqrt(2*g*h),1)) for m in(.5,1,1.5) for h in(.75,1.5,1.9)})
print('topple, mast +1096, 1 kg hands: M 26.5 CoM 0.50 -> %.0f J; head at 1.5 m lands at about %.1f m/s'%(26.5*g*.45,math.sqrt(3*g*1.5)))
print('stairs one storey 2.6 m: %.0f J'%(24.5*g*2.6))
print('grip hold after cut 7..8 N, mu .3/.45:',[round(2*n*m/g,2) for n in(7,8) for m in(.3,.45)],'kg; 14 N',[round(28*m/g,2) for m in(.3,.45)])
