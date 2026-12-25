# K5 power drawing and stop table

Specified, not built or tested. One truth for all part notes: where a note and this table differ, this table counts.

```
 6S pack 22 V ─ pack board (over-current, under-voltage, 60 °C) ─ F0 20 A
        │
        ├─ F1 3 A ── logic supply: motor board, computer, Wi-Fi, sensors, head, lights
        │            (stays on after a stop, so the robot can say why it stopped)
        │
        └─ K1 main relay (two contacts in series, checked against each other)
             │   coil circuit, all in series, all normally closed:
             │   stop button CHEST ─ stop button BASE (rear) ─ battery door switch
             │   ─ 70 °C thermal cut-out in pack ─ watchdog contact ─ RESET (by hand)
             │
             ├─ F2 10 A  tracks ── brake inputs also fed straight from 4 corner + 4 inner cliff sensors,
             │                      bumpers and guards (cut wire = stop)
             ├─ F3 10 A  lift ──── UP above +160 mm only through the FEET circuit
             ├─ F4 10 A  right arm + hand ─ lengthening OUT only through the FEET circuit
             ├─ F5 10 A  left arm + hand  ─ lengthening OUT only through the FEET circuit
             └─ F6 7.5 A legs and guards ─ folding only with mast < 160 mm and both arm pins home

 FEET circuit (series): 4 leg-out switches ─ 4 foot switches (close 8 N, open 5 N)
   branch CORNER (4 legs at 120..150°): both arms out, mast to the top
   branch SIDE   (a pair at 110°): one arm out only, mast to +160 mm at most
```

F2 to F6: each branch has its own fuse and its own spring brakes and pins. Brakes and pins are held OPEN by power from the same branch, after its fuse. So whatever cuts a motor also closes what holds it.

| Motor | What holds it with no power | Stop button, watchdog (board silent 100 ms), door, heat | Pack empty or F0 blown | Its own fuse blown | Home server or Wi-Fi silent |
|---|---|---|---|---|---|
| Tracks | spring brake on each motor (specified) | off, brake closes | same | same; both tracks stop | stops, powered |
| Lift | 3 N·m spring brake on the chain wheel (drawn) | off, brake closes; does not come down by itself | same | same | holds, powered |
| Waist | worm that can't be turned back (drawn) | off, holds | same | same | holds |
| Shoulder | 3 spring pins in a ring of 36 holes (drawn); motor windings shorted | off; caught within about 3.4° | same | same; the other arm stops too | holds, powered |
| Sideways swing | worm on a serial servo (drawn) | off, holds | same | same | holds |
| Elbow, wrist tilt | spring pin (drawn) | off; caught within 4° and 5° | same | same | holds, powered |
| Hand turn | worm (specified) | off, holds | same | same | holds |
| Upper arm and forearm length | screw with a lead of 1.5 or 1 mm (drawn); lock pin when short (drawn) | off, holds | same | same | holds |
| Fingers | one-way clutch and slipping disc (drawn) | off; holds 7 to 8 N a side, can be pulled open, red tab lets go | same | same | keeps the grip it has |
| Leg press | screw with a lead of 1.5 mm (drawn) | off, holds | same | same | holds |
| Leg swing | worm (drawn) | off, holds | same | same | holds |
| Guards | light spring down (specified) | off, fall shut | same | same | hold |
| Head | friction only; no danger | stays on, does not move | off | off (F1) | stops |

Rules in the motor board, which need power:
- The clutch in each arm-lengthening drive slips at about 1.5 times the most that friction needs: about 300 N on the upper arm's screw, 100 N on the forearm's. So a clutch does NOT keep the push on a person below 25 N. The board must stop the drive when its current is 25 N above what that load should need, and that is only as good as the friction it has learned.
- Legs swing only while their feet are off the floor.
- A leg that points straight to the side (90°) never reaches the floor, because pressing turns it round its own length. The nearest useful angle is about 110°. This was wrong in K4 and in the first K5 table.
- A foot switch opens while an arm is out or the mast is above +160 mm: arms stop, pull in, mast comes down at 40 mm/s, and only then may anything else move. Pressing a stop button at that moment wins: everything freezes where it is.
- F1 blown: the watchdog contact opens, so it counts as a stop.
- One arm's fuse blown: the board stops the whole robot and lowers the mast if the feet are planted.
- 15 % battery left: goes home. 8 %: puts down what it holds, pulls in, lowers, folds. It must never reach the pack's own cut-off with an arm out.
- Reset is by hand at the robot. Nothing moves by itself after a reset.

What a stop does NOT do: it does not lower the mast or free a trapped hand. For that: red tab on the hand; push the finger open (about 8 N a side); a hand crank on the lift (specified, not drawn).
A thing held with 14 N can drop when power goes: 7 to 8 N a side is left. A 0.5 kg mug round its body is then only just held; by its handle it stays hooked but can tilt and spill. Carry such things low, and never over a person or a pet.
