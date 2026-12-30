import sys,math; sys.path.insert(0,sys.argv[1])
try:
  from opendbc.car.hyundai.interface import CarInterface
  from opendbc.car.hyundai.values import CAR, CarControllerParams
  from opendbc.car.vehicle_model import VehicleModel
  CP=CarInterface.get_non_essential_params(CAR.KIA_EV6_2025); VM=VehicleModel(CP); P=CarControllerParams(CP)
  K=lambda v: math.degrees(VM.get_steer_from_curvature(1.,v,0))
  print('slip',VM.sF if hasattr(VM,'sF') else '')
except Exception as e:
  print('fallback',repr(e))
  K=lambda v: math.degrees(2.9*14.26*(1+0.0008898*v*v))
print('mph  m/s | 175deg radius | angle@3.0m/s2 | binding | op rate deg/s | car rate | per-frame min | with 5 cap | secs 0-175 at min(233)')
for mph in (5,8,10,12,14,16,18,20,22,25,30):
  v=mph*.44704; k=K(v); s=max(v-1,1)
  a3=3.0/v**2*k; r=k/175
  op=5.0/v**2*k; car=3.5886/s**2*K(s); pf=min(op,car)/100
  print(f'{mph:3d} {v:5.2f} | {r:5.1f} m | {a3:6.0f} | {"175 cap" if a3>175 else "3.0 m/s2":8s} R={k/min(a3,175):5.1f} | {op:5.0f} | {car:5.0f} | {pf:5.2f} | {min(pf,5):4.2f} deg')
