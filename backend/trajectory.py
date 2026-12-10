"""Simulation-only reference planner; not a hardware controller."""
import math

LIMITS = ((0,90),(-90,90),(-45,45),(-20,70))

def plan(start, end, duration, hz=50):
    if len(start)!=4 or len(end)!=4:
        raise ValueError("Four axes required")
    if not math.isfinite(duration) or not 0 < duration <= 120 or not isinstance(hz,int) or not 1 <= hz <= 100:
        raise ValueError("Invalid timing")
    for pose in (start,end):
        for x,(lo,hi) in zip(pose,LIMITS):
            if not math.isfinite(x) or not lo <= x <= hi:
                raise ValueError("Outside simulation limits")
    n=math.ceil(duration*hz)
    for i in range(n+1):
        u=i/n
        s=u**3*(10-15*u+6*u*u)
        yield (duration*u, tuple(a+(b-a)*s for a,b in zip(start,end)))
