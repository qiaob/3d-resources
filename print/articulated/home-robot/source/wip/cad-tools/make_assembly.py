o=[];p=o.append
def fx(n,a,b): p(f'  joint {n} = fixed({a}, {b}, same_way: true)')
def pr(n,a,b,lim,f=None): p(f'  joint {n} = prismatic({a}, {b}, same_way: true, '+(f'follows: {f}, ratio: 1' if f else f'limit: 0..{lim} mm')+f', at: {D[f or n]} mm)')
def rv(n,a,b,lo,hi,f=None): p(f'  joint {n} = revolute({a}, {b}, same_way: true, '+(f'follows: {f}, ratio: 1' if f else f'limit: {lo}..{hi} deg')+f', at: {D[f or n]} deg)')
def use(n,f,x=''): p(f'  use {n} = part("{f}.part"{", "+x if x else ""})')
import math
def LOOP(n,e,s):
    P=D['press_'+e];t=math.radians(P+7.5);y,z=-30*math.sin(t),30*math.cos(t)*s
    h=25 if s>0 else -24.5;d=math.sqrt(52**2-(h-z)**2);ny=y+s*d
    ang=math.degrees(math.atan2(s*(h-z),d))-P*s
    p(f'  joint link_turn_{n} = revolute(lever_{n}.pin, link_{n}.lever, same_way: true, free: true, at: {ang:.3f} deg)')
    p(f'  joint nut_slide_{n} = prismatic(press_drive_{n}.nut, nut_{n}.slide, same_way: true, free: true, at: {abs(-108*s+ny):.3f} mm)')
    p(f'  close nut_pin_{n} = revolute(link_{n}.nut, nut_{n}.pin, same_way: true)')
arm=dict(shoulder=0,spread=0,upper_out=0,elbow=0,fore_out=0,wrist=0,turn=0,grip=0,release=0)
mm={'lift','basket_out','basket_up','mast_trip'}|{f'{a}_{k}' for a in 'rl' for k in('upper_out','fore_out','lock','upper_trip','fore_trip')}
B=dict(guard_front=0,guard_rear=0,basket_out=72,basket_up=0,legs_front=135,legs_rear=135,press_front=4.5,press_rear=14.85,neck_up=90,head_pan=0,head_tilt=10,waist=0)
S=dict(guard_front=0,guard_rear=0,basket_out=0,basket_up=0,legs_front=0,legs_rear=0,press_front=0,press_rear=0,lift=0,waist=0,neck_up=0,head_pan=180,head_tilt=0)
short=dict(turn=90,shoulder=-160,elbow=160,wrist=70)
def A(a,**k): return {f'{a}_{j}':v for j,v in {**arm,**k}.items()}
def full(v):
    v=dict(v)
    v['mast_trip']=7 if v['lift'] else 0
    for a in 'rl':
        v[a+'_lock']=0 if v[a+'_upper_out'] or v[a+'_fore_out'] else 6
        v[a+'_upper_trip']=7 if v[a+'_upper_out'] else 0; v[a+'_fore_trip']=7 if v[a+'_fore_out'] else 0
    return v
far=dict(upper_out=92,fore_out=84,elbow=4,turn=90,grip=28)
poses=dict(
 stowed={**S,**A('r',**short),**A('l',**{**short,'turn':-90})},
 bed_reach={**B,'lift':55,**A('r',shoulder=-12,**far),**A('l',shoulder=-12,**{**far,'turn':-90})},
 one_arm_far={**B,'lift':55,**A('r',shoulder=-12,**far),**A('l',shoulder=-100,elbow=60,grip=15)},
 both_sides={**B,'lift':60,**A('r',shoulder=-5,spread=90,**far),**A('l',shoulder=-5,spread=90,**far)},
 behind={**B,'lift':60,'head_pan':180,**A('r',shoulder=-172,spread=0,**{**far,'elbow':0}),**A('l',shoulder=-172,spread=0,**{**far,'elbow':0})},
 waist_turned={**B,'lift':60,'waist':90,**A('r',shoulder=-12,**far),**A('l',shoulder=-90,elbow=60)},
 high_shelf={**B,'lift':137,**A('r',shoulder=20,upper_out=45,fore_out=45,elbow=10,grip=28),**A('l',shoulder=20,upper_out=45,fore_out=45,elbow=10,grip=28)},
 two_heights={**B,'lift':80,**A('r',shoulder=80,upper_out=92,fore_out=84,elbow=5,grip=20),**A('l',shoulder=-80,upper_out=80,fore_out=80,elbow=10,grip=20)})
poses={k:full(v) for k,v in poses.items()}
D=full({**B,'lift':60,'head_pan':25,**A('r',shoulder=-14,upper_out=85,fore_out=78,elbow=8,turn=90,grip=28),**A('l',shoulder=-50,spread=55,upper_out=37,elbow=75,fore_out=45,wrist=-10,grip=18)})
p('partdown 3\nassembly "Home helper robot" {\n  // Body, with the tracks bolted straight to it')
use('hull','hull');use('battery','battery');use('battery_door','battery_door');use('cowl','cowl');use('fender','fender');use('bumpers','bumper','copies: 2')
fx('battery_mount','hull.battery','battery.base');fx('door_mount','hull.origin','battery_door.origin');fx('cover','hull.origin','cowl.origin');fx('fender_mount','hull.origin','fender.origin');fx('bumper_a','hull.bumper_front','bumpers[0].mount');fx('bumper_b','hull.bumper_rear','bumpers[1].mount')
use('guards','skirt','copies: 2');use('seal','mast_seal');use('lift_drive','lift_drive');use('scanners','lidar','copies: 2');use('computer','computer');use('ballast','ballast');use('ballast_rear','ballast_rear');fx('ballast_a','hull.origin','ballast.origin');fx('ballast_b','hull.origin','ballast_rear.origin');fx('scanner_a','hull.scanner_front','scanners[0].base_seat');fx('scanner_b','hull.scanner_rear','scanners[1].base_seat');fx('computer_mount','cowl.computer','computer.hang');fx('seal_mount','cowl.seal','seal.seat');use('lift_chain','lift_chain');use('lift_case','lift_case');fx('lift_drive_mount','hull.origin','lift_drive.origin');fx('chain_mount','hull.origin','lift_chain.origin');fx('case_mount','hull.origin','lift_case.origin')
use('low_stop','stop_button');fx('low_stop_mount','cowl.low_stop','low_stop.seat')
rv('guard_front','hull.guard_front','guards[0].hinge',-3,90);rv('guard_rear','hull.guard_rear','guards[1].hinge',-3,90)
for a,k in(('r',1),('l',-1)):
  use(f'frame_{a}','track_frame',f'side: {k}');use(f'belt_{a}','track_belt',f'side: {k}')
  p(f'  frame track_place_{a} = place(origin: [0, 0, 0], z: [{k}, 0, 0], x: [0, 1, 0])')
  fx(f'track_{a}',f'track_place_{a}',f'frame_{a}.rail');fx(f'belt_mount_{a}',f'frame_{a}.rail',f'belt_{a}.rail')
  use(f'track_drive_{a}','track_drive');use(f'track_gear_{a}','track_gear');fx(f'track_drive_mount_{a}',f'frame_{a}.drive',f'track_drive_{a}.seat');fx(f'track_gear_mount_{a}',f'frame_{a}.gear',f'track_gear_{a}.seat')
  for e,s in(('front',1),('rear',-1)): use(f'eye_{e}_{a}','cliff_eye',f'side: {k}, end: {-s}');fx(f'eye_mount_{e}_{a}',f'frame_{a}.eye_{e}',f'eye_{e}_{a}.seat')
p('\n  // Four corner legs swing out to brace the robot like the feet of a crane, and fold flat along the tracks.')
p('  // why: each leg has its own two motors, to stand on uneven floors. The first build does not climb: the legs stop at 150 deg, so they can not point ahead.\n  // rough: here left and right share a slider.')
for e,s in(('front',1),('rear',-1)):
  for a,k in(('r',1),('l',-1)):
    n=f'{e}_{a}';use('knee_'+n,'leg_joint',f'side: {k}, end: {s}');use('leg_'+n,'leg',f'way: {-k*s}')
    use('pin_'+n,'leg_pin');use('load_'+n,'foot_switch');fx('pin_mount_'+n,f'knee_{n}.pin',f'pin_{n}.hinge');fx('load_mount_'+n,f'leg_{n}.switch_seat',f'load_{n}.seat')
    use('swing_leg_'+n,'leg_drive');fx('swing_leg_mount_'+n,f'leg_{n}.drive',f'swing_leg_{n}.seat')
    use('press_drive_'+n,'press_drive');use('lever_'+n,'press_lever',f'end: {s}');use('link_'+n,'press_link',f'way: {s}');use('nut_'+n,'press_nut')
    fx('press_drive_mount_'+n,f'frame_{a}.press_{e}',f'press_drive_{n}.seat');fx('lever_mount_'+n,f'knee_{n}.lever',f'lever_{n}.shaft')
    sfx='' if a=='r' else '_left'
    rv(f'press_{e}{sfx}',f'frame_{a}.{e}_axle',f'knee_{n}.tilt',-45,30,None if a=='r' else f'press_{e}')
    LOOP(n,e,s)
    rv(f'legs_{e}{sfx}',f'knee_{n}.hinge',f'leg_{n}.hinge',0,150,None if a=='r' else f'legs_{e}')
p('\n  // Basket: lifts off by hand, and its rings pull up when it is needed.')
use('basket','basket_tray');use('basket_rear','basket_drawer');use('basket_wall_front','basket_wall','width: 127.8 mm, slotted: 0, button_y: -25 mm');use('basket_wall_rear','basket_wall','width: 132.2 mm, slotted: 1, back: 12 mm, button_y: 5 mm')
fx('basket_seat','cowl.basket','basket.seat');pr('basket_out','basket.slide','basket_rear.slide',72);pr('basket_up','basket_rear.ring','basket_wall_rear.ring',62);pr('basket_up2','basket.ring','basket_wall_front.ring',62,'basket_up')
p('\n  // Mast: one slider raises its eight moving tubes together.')
for i in range(9): use(f'm{i}','mast_stage',f'size: {72-4*i} mm')
fx('mast_base','hull.mast_foot','m0.foot')
for i in range(1,9): pr('lift'+(str(i) if i>1 else ''),f'm{i-1}.foot',f'm{i}.foot',137,'lift' if i>1 else None)
p('\n  // Torso turns on the mast, and carries a shoulder at each side.')
use('torso','torso');use('stop_button','stop_button');fx('stop_mount','torso.stop_button','stop_button.seat');use('trip_mast','trip_mast');use('waist_drive','waist_drive');fx('waist_drive_mount','torso.foot','waist_drive.foot')
for a,k in(('r',1),('l',-1)): use(f'shoulder_lock_{a}','shoulder_lock',f'side: {k}');fx(f'shoulder_lock_mount_{a}','torso.locks',f'shoulder_lock_{a}.seat')
p('');rv('waist','m8.head','torso.foot',-180,180);pr('mast_trip','torso.trip','trip_mast.seat',7)
p('\n  // The head with its screen and cameras turns a full circle on its own.')
for n,f in(('lug','neck_lug'),('neck','neck'),('yoke','head_yoke'),('head','head')): use(n,f)
fx('lug_mount','torso.neck','lug.foot');rv('neck_up','lug.hinge','neck.base',0,90);rv('head_pan','neck.pan','yoke.pan',-180,180);rv('head_tilt','yoke.tilt','head.tilt',-30,30)
for a,b,k in(('r','right',1),('l','left',-1)):
  p(f'\n  // {b.capitalize()} arm: swings front, up, down and back, and out sideways; both halves get longer.')
  use(f'shoulder_{a}','shoulder',f'side: {k}');use(f'upper_{a}','upper_arm',f'side: {k}');use(f'swing_drive_{a}','swing_drive',f'side: {k}');fx(f'swing_drive_mount_{a}',f'upper_{a}.swing_drive',f'swing_drive_{a}.seat')
  use(f'swing_cover_{a}','swing_cover',f'side: {k}');fx(f'swing_cover_mount_{a}',f'upper_{a}.swing_drive',f'swing_cover_{a}.seat');use(f'upper_cover_{a}','drive_cover',f'side: {k}');fx(f'upper_cover_mount_{a}',f'upper_{a}.drive',f'upper_cover_{a}.seat')
  use(f'u{a}1','arm_mid');use(f'u{a}2','arm_tube','step: 3, wide: 36 mm, length: 122 mm');use(f'upper_drive_{a}','arm_drive',f'side: {k}');fx(f'upper_drive_mount_{a}',f'upper_{a}.drive',f'upper_drive_{a}.seat')
  use(f'elbow_{a}','elbow');use(f'fore_{a}','forearm',f'side: {k}')
  use(f'f{a}1','arm_mid','wide: 24 mm, tall: 26 mm, length: 119 mm, nut_size: 10 mm, screw: 6 mm');use(f'f{a}2','arm_tube','step: 3, wide: 28 mm, length: 113 mm');use(f'fore_drive_{a}','arm_drive',f'side: {k}, offset: 29.5 mm, screw_size: 6 mm, belt_at: 30.4 mm, tip_at: 136 mm, motor_at: 41.6 mm');fx(f'fore_drive_mount_{a}',f'fore_{a}.drive',f'fore_drive_{a}.seat')
  use(f'fore_cover_{a}','drive_cover',f'side: {k}, offset: 29.5 mm, inner: 16.1 mm, start_at: 30.1 mm, end_at: 91.4 mm, lip: 1.2 mm, lip_wide: 19 mm, lip_tall: 27 mm, lip_at: 33.8 mm');fx(f'fore_cover_mount_{a}',f'fore_{a}.drive',f'fore_cover_{a}.seat')
  use(f'elbow_drive_{a}','elbow_drive');use(f'fork_{a}','wrist_fork',f'side: {k}');use(f'wrist_drive_{a}','wrist_drive',f'side: {k}');use(f'wrist_cover_{a}','wrist_cover',f'side: {k}');use(f'wrist_{a}','wrist',f'side: {k}');use(f'palm_{a}','palm');use(f'palm_cover_{a}','palm_cover');use(f'grip_drive_{a}','grip_drive');use(f'release_{a}','release_lever');use(f'finger_slide_{a}','finger_slide');use(f'thumb_slide_{a}','thumb_slide');use(f'finger_crank_{a}','finger_crank','base: 9 mm, inner: 13.7 mm, pin_from: 17 mm, pin_to: 21 mm');use(f'thumb_crank_{a}','finger_crank','base: 0 mm, inner: 9.2 mm, pin_from: 21.6 mm, pin_to: 24.7 mm');use(f'pad_cores_{a}','pad_core','width: 13 mm, copies: 2');use(f'thumb_core_{a}','pad_core','width: 26 mm, slot_width: 14.4 mm');use(f'fingers_{a}','finger','width: 9 mm, copies: 2');use(f'thumb_{a}','finger','width: 18 mm');use(f'pads_{a}','finger_pad','copies: 2');use(f'thumb_pad_{a}','thumb_pad');use(f'thumb_nail_{a}','finger_nail')
  rv(f'{a}_shoulder',f'torso.shoulder_{b}',f'shoulder_{a}.pitch',-190,120)
  rv(f'{a}_spread',f'shoulder_{a}.spread_{b}',f'upper_{a}.hinge',-20,90)
  for seg,h,T in(('u','upper',92),('f','fore',84)):
    j=f'{a}_{h}_out'
    pr(j,f'{h}_{a}.tip',f'{seg}{a}1.tip',T)
    pr(f'{j}2',f'{seg}{a}1.tip',f'{seg}{a}2.tip',T,j)
  fx(f'elbow_mount_{a}',f'u{a}2.tip',f'elbow_{a}.mount');fx(f'fork_mount_{a}',f'f{a}2.tip',f'fork_{a}.mount')
  fx(f'elbow_drive_mount_{a}',f'fore_{a}.elbow',f'elbow_drive_{a}.elbow');fx(f'wrist_drive_mount_{a}',f'fork_{a}.mount',f'wrist_drive_{a}.mount');fx(f'wrist_cover_mount_{a}',f'fork_{a}.mount',f'wrist_cover_{a}.mount')
  fx(f'grip_drive_mount_{a}',f'palm_{a}.roll',f'grip_drive_{a}.roll');fx(f'palm_cover_mount_{a}',f'palm_{a}.roll',f'palm_cover_{a}.roll');rv(f'{a}_release',f'palm_{a}.release',f'release_{a}.pivot',0,13)
  fx(f'finger_crank_mount_{a}',f'fingers_{a}[1].pivot',f'finger_crank_{a}.finger');fx(f'thumb_crank_mount_{a}',f'thumb_{a}.pivot',f'thumb_crank_{a}.thumb')
  rv(f'{a}_elbow',f'elbow_{a}.elbow',f'fore_{a}.elbow',0,162)
  rv(f'{a}_wrist',f'fork_{a}.wrist',f'wrist_{a}.pitch',-80,80)
  rv(f'{a}_turn',f'wrist_{a}.roll',f'palm_{a}.roll',-180,180)
  rv(f'{a}_grip',f'palm_{a}.finger_a',f'fingers_{a}[0].pivot',-2,60)
  rv(f'{a}_grip_b',f'palm_{a}.finger_b',f'fingers_{a}[1].pivot',-2,60,a+'_grip')
  rv(f'{a}_grip_c',f'palm_{a}.thumb',f'thumb_{a}.pivot',-2,60,a+'_grip')
  p('  // Two toothed slides turn all three fingers at once, one down and one up.')
  for n,k in(('finger',-1),('thumb',1)): p(f'  joint {a}_{n}_slide = prismatic(palm_{a}.slides, {n}_slide_{a}.roll, same_way: true, follows: {a}_grip, ratio: {k*.1443} mm/deg, at: {k*.1443*D[a+"_grip"]:.3f} mm)')
  p('  // A second rod in each finger keeps its pad parallel to the others.')
  for n,l,m in(('pad',f'fingers_{a}[0]',f'pads_{a}[0]'),('pad_b',f'fingers_{a}[1]',f'pads_{a}[1]'),('pad_c',f'thumb_{a}',f'thumb_pad_{a}')): p(f'  joint {a}_{n} = revolute({l}.pad, {m}.joint, same_way: true, follows: {a}_grip, ratio: -1, at: {-D[a+"_grip"]} deg)')
  for n,c,d in(('a',f'pads_{a}[0]',f'pad_cores_{a}[0]'),('b',f'pads_{a}[1]',f'pad_cores_{a}[1]'),('c',f'thumb_pad_{a}',f'thumb_core_{a}')): fx(f'core_mount_{n}_{a}',c+'.joint',d+'.joint')
  fx(f'nail_mount_c_{a}',f'thumb_pad_{a}.joint',f'thumb_nail_{a}.joint')
  p('  // Lock pin: sprung into the short arm, and pulled back only when all four feet stand on the floor.')
  use(f'lock_{a}','lock_solenoid');use(f'lock_pin_{a}','lock_pin');fx(f'lock_mount_{a}',f'upper_{a}.lock_seat',f'lock_{a}.seat');pr(f'{a}_lock',f'lock_{a}.seat',f'lock_pin_{a}.seat',6)
  p('  // Trip plates: sprung out 7 mm where tubes close, and pushed home when short.')
  use(f'trip_upper_{a}','trip_arm','wide: 36 mm');use(f'trip_fore_{a}','trip_arm','wide: 28 mm, pin_z: 13.4 mm')
  pr(f'{a}_upper_trip',f'elbow_{a}.trip',f'trip_upper_{a}.seat',7);pr(f'{a}_fore_trip',f'fork_{a}.trip',f'trip_fore_{a}.seat',7)
p('')
for n,v in poses.items(): p(f'  pose {n} = ['+', '.join(f'{k}: {x} '+('mm' if k in mm else 'deg') for k,x in v.items())+']')
p('}')
print('\n'.join(o))
