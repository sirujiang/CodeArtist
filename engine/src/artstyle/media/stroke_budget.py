"""Resolution-independent budgets for broad, structural and refining strokes.
Budgets describe proposed brush gestures, not recovered human stroke counts.
"""
from dataclasses import dataclass
import math
@dataclass(frozen=True)
class StrokePass:
    stage:int
    count:int
    length:float
    width:float

def region_passes(area,canvas_size,coverage,budget=11000,surface='flat'):
    if not isinstance(budget,int) or budget<0:raise ValueError('stroke_budget must be a nonnegative integer')
    if not math.isfinite(coverage) or coverage<0:raise ValueError('coverage must be finite and nonnegative')
    if surface not in ('flat','water','foliage','detail'):raise ValueError('unknown stroke surface')
    total_area=canvas_size[0]*canvas_size[1]
    fraction=max(0,min(1,area/total_area))
    emphasis={'flat':.55,'water':1.,'foliage':1.15,'detail':.45}[surface]
    total=round(budget*fraction*coverage/2.4*emphasis)
    # Sizes follow the canvas, not output pixels, so supersampling cannot add detail.
    scale=math.sqrt(total_area/(680*680))
    result=[]
    allocated=0
    for stage,share,length,width in [(0,.06,22,12),(1,.54,7.5,5.0),(2,.40,3.8,2.6)]:
        count=round(total*share) if stage<2 else total-allocated
        allocated+=count
        result.append(StrokePass(stage,count,length*scale,width*scale))
    return result
