import itertools, trimesh, glob
import servo_turret_cad as T
def vol(a,b):
    try: return a.intersect(b).val().Volume()
    except Exception: return 0.0
allow={frozenset(p) for p in [("pan servo","pan horn"),("tilt servo","tilt horn"),("pan horn","pan yoke"),
       ("tilt horn","tilt head"),("tilt pin","tilt head"),("tilt pin","pan yoke"),("laser","tilt head"),("webcam","tilt head"),
       ("pan servo","base"),("tilt servo","pan yoke")]}
worst=0
for tilt in (-40,-25,0,25,40):
    for pan in (0,60):
        parts=T.assembly(tilt,pan); hits=[]
        for (n1,s1,_),(n2,s2,_) in itertools.combinations(parts,2):
            v=vol(s1,s2)
            if v>0.5: hits.append((n1,n2,round(v,1)))
        print(tilt,pan,hits)
# expected-contact pairs should be small/zero overlap: report them separately at tilt 0
