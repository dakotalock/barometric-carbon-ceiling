#!/usr/bin/env python3
"""Carbon feed ceilings for a hypothetical isothermal, single-port headspace."""
import csv
from datetime import datetime, timedelta
import hashlib
import json
import math
from pathlib import Path
import sys

R = 8.31446261815324
M_CO2 = .0440095
PPM = 420
T_K = 298.15


def inc(x):
    return max(0., x)


def variation(values):
    return sum(inc(b-a) for a,b in zip(values,values[1:]))


def box_bounds(box):
    """Sharp min and max of positive variation over independently bounded knots."""
    if not box or any(not math.isfinite(lo) or not math.isfinite(hi) or lo>hi for lo,hi in box):
        raise ValueError("Need nonempty finite pressure bands with lower <= upper.")
    z=box[0][1]
    cost=0.
    ends=box[0]
    scores=(0.,0.)
    for a,b in box[1:]:
        zz=min(b,max(a,z))
        cost+=inc(zz-z)
        z=zz
        scores=tuple(max(v+inc(new-old) for old,v in zip(ends,scores)) for new in (a,b))
        ends=(a,b)
    return cost,max(scores)


def burden(pressure_variation_hpa, temp=T_K, ppm=PPM):
    """kg CO2 per cubic metre of headspace, under the specified ideal gas model."""
    return pressure_variation_hpa * 100 * (ppm*1e-6) * M_CO2 / (R*temp)


def lagged_hourly(values, tau):
    """Endpoint reservoir pressures with linear forcing over each one-hour interval."""
    if tau == 0:
        return list(values)
    if not math.isfinite(tau) or tau<0:
        raise ValueError("Pressure lag must be nonnegative.")
    a=-math.expm1(-1/tau)
    path=[values[0]]
    for p,q in zip(values,values[1:]):
        path.append(path[-1]+a*(p-path[-1])+(1-tau*a)*(q-p))
    return path


def lagged_variation(values, tau):
    """Exact positive variation within the linear interpolation + linear lag model."""
    path=lagged_hourly(values,tau)
    if tau==0:
        return variation(path)
    v=0.
    for p,q,z,end in zip(values,values[1:],path,path[1:]):
        slope=q-p
        if slope and ((p-z)*(q-end)<0):
            # At a turning point z(t)=p+slope*t and the derivative changes sign.
            ratio=tau*slope/(z-p+tau*slope)
            t=-tau*math.log(ratio)
            mid=p+slope*t
            v+=inc(mid-z)+inc(end-mid)
        else:
            v+=inc(end-z)
    return v


def make_rows(filenames):
    for src in filenames:
        raw=src.read_bytes()
        obj=json.loads(raw)
        hourly=obj["hourly"]
        values=hourly["surface_pressure"]
        if len(values)!=8784 or len(hourly["time"])!=8784 or any(v is None for v in values):
            raise ValueError("Need a complete leap-year hourly sequence.")
        times=[datetime.fromisoformat(t) for t in hourly["time"]]
        if times[0] != datetime(2024,1,1) or any(b-a != timedelta(hours=1) for a,b in zip(times,times[1:])):
            raise ValueError("Pressure series must be in order and on exactly one-hour intervals.")
        digest=hashlib.sha256(json.dumps([hourly["time"],values],separators=(",",":")).encode()).hexdigest()
        p0=math.fsum(values)/len(values)
        for band in (0,.05,.1,.25):
            lo,hi=box_bounds([(p-band,p+band) for p in values])
            yield (src.stem,digest,"knot_band",str(band),len(values),
                   f"{p0:.6f}",f"{lo:.6f}",f"{hi:.6f}",f"{burden(lo):.8f}",f"{burden(hi):.8f}")
        for step in (3,6,24):
            indexes=list(range(0,len(values),step))
            if indexes[-1]!=len(values)-1:
                indexes.append(len(values)-1)
            v=variation([values[i] for i in indexes])
            yield (src.stem,digest,"coarsen_hour_stride",str(step),len(indexes),
                   f"{p0:.6f}",f"{v:.6f}",f"{v:.6f}",f"{burden(v):.8f}",f"{burden(v):.8f}")
        for lag in (1,3,12):
            v=lagged_variation(values,lag)
            yield (src.stem,digest,"lag_linear_model",str(lag),len(values),
                   f"{p0:.6f}",f"{v:.6f}",f"{v:.6f}",f"{burden(v):.8f}",f"{burden(v):.8f}")


if __name__=="__main__":
    w=csv.writer(sys.stdout,lineterminator="\n")
    w.writerow(("site","input_time_and_pressure_sha256","kind","argument","knots","mean_pressure_hpa",
                "positive_variation_low_hpa","positive_variation_high_hpa",
                "co2_feed_low_kg_per_m3_headspace","co2_feed_high_kg_per_m3_headspace"))
    w.writerows(make_rows([Path(x) for x in sys.argv[1:]]))
