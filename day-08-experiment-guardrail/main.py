"""Fixed-horizon two-arm conversion experiment with Wilson score intervals."""
import json
import math
import sys


def wilson(success,n,z):
    if type(n) is not int or type(success) is not int or n<=0 or not 0<=success<=n:
        raise ValueError('invalid count')
    p=success/n
    d=1+z*z/n
    center=(p+z*z/(2*n))/d
    radius=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return p,max(0.,center-radius),min(1.,center+radius)


def compare(control, variant, min_lift=0.005, max_harm=0.01, z=1.96):
    if not (math.isfinite(z) and z>0 and math.isfinite(min_lift) and min_lift>=0 and math.isfinite(max_harm) and max_harm>=0):
        raise ValueError('invalid decision thresholds')
    p,l,u=wilson(control['success'],control['n'],z)
    q,a,b=wilson(variant['success'],variant['n'],z)
    diff=q-p
    # Newcombe hybrid score interval for difference in independent proportions.
    lower=diff-math.hypot(q-a,u-p)
    upper=diff+math.hypot(b-q,p-l)
    decision='consider_rollout' if lower>=min_lift else 'harm_signal' if upper < -max_harm else 'inconclusive'
    return {'control_rate':p,'variant_rate':q,'absolute_lift':diff,'interval':[lower,upper],'decision':decision}


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        print(json.dumps(compare(**json.load(f)), indent=2))
