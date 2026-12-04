"""Mean north celestial pole: Vondrak et al. 2011 Eq. 9, Table 2.
Reference coefficients and comparison fixture: ERFA eraLtpequ (see NOTICE).
Educational scope: Julian epochs -12000..16000, fixed J2000 star positions.
"""
import argparse
import json
import math

MIN_EPOCH, MAX_EPOCH = -12000, 16000
POLY_X = (5453.282155, .4252841, -.00037173, -.000000152)
POLY_Y = (-73750.930350, -.7675452, -.00018725, .000000231)
TERMS = (
    (256.75,-819.940624,75004.344875,81491.287984,1558.515853),
    (708.15,-8444.676815,624.033993,787.163481,7774.939698),
    (274.20,2600.009459,1251.136893,1251.296102,-2219.534038),
    (241.45,2755.175630,-1102.212834,-1257.950837,-2523.969396),
    (2309.00,-167.659835,-2660.664980,-2966.799730,247.850422),
    (492.20,871.855056,699.291817,639.744522,-846.485643),
    (396.10,44.769698,153.167220,131.600209,-1393.124055),
    (288.90,-512.313065,-950.865637,-445.040117,368.526116),
    (231.10,-819.415595,499.754645,584.522874,749.045012),
    (1610.00,-538.071099,-145.188210,-89.756563,444.704518),
    (620.00,-189.793622,558.116553,524.429630,235.934465),
    (157.87,-402.922932,-23.923029,-13.549067,374.049623),
    (220.30,179.516345,-165.405086,-210.157124,-171.330180),
    (1200.00,-9.814756,9.344131,-44.919798,-22.899655),
)
# Rounded SIMBAD ICRS coordinates at J2000. Frame bias neglected.
STARS = {
    'Polaris': ((2,31,49.09456),(89,15,50.7923)),
    'Thuban': ((14,4,23.3575968507),(64,22,33.130623243)),
    'Vega': ((18,36,56.33635),(38,47,1.2802)),
}

def pole(epoch):
    if not math.isfinite(epoch) or not MIN_EPOCH <= epoch <= MAX_EPOCH:
        raise ValueError('Julian epoch outside educational range [-12000,16000]')
    t = (epoch - 2000)/100
    # Both axes use the same phase for each reference term. Reuse the
    # trigonometric values without changing coefficient or summation order.
    phases = tuple((r, math.cos(math.tau*t/r[0]), math.sin(math.tau*t/r[0])) for r in TERMS)
    def series(poly, ci, si):
        return math.fsum([c*t**i for i,c in enumerate(poly)] + [r[ci]*co+r[si]*si_value for r,co,si_value in phases])*math.pi/(180*3600)
    x,y = series(POLY_X,1,3),series(POLY_Y,2,4)
    return (x,y,math.sqrt(max(0,1-x*x-y*y)))

def star_vector(name):
    ra,dec = STARS[name]
    a = math.radians(15*(ra[0]+ra[1]/60+ra[2]/3600))
    d = math.radians(dec[0]+dec[1]/60+dec[2]/3600)
    return (math.cos(d)*math.cos(a),math.cos(d)*math.sin(a),math.sin(d))

def separation(a,b):
    cross = (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    return math.degrees(math.atan2(math.hypot(*cross),sum(x*y for x,y in zip(a,b))))

def evaluate(epoch):
    p = pole(epoch)
    distances = {name:separation(p,star_vector(name)) for name in STARS}
    return {'julian_epoch_tt':epoch,'pole_j2000':p,'fixed_star_separation_deg':distances,'closest_of_three':min(distances,key=distances.get)}

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--epoch',type=float,default=2000)
    args=parser.parse_args()
    try: print(json.dumps(evaluate(args.epoch),indent=2,allow_nan=False))
    except ValueError as e: parser.error(str(e))
