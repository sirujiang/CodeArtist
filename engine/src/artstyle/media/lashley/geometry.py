"""Standard normalized node geometry."""
from ...core.geometry import ellipse_points
def build_layout(scene,size):
    result=[]
    for node in scene["nodes"]:
        n=dict(node)
        if n["kind"]=="ellipse":n["points"]=ellipse_points(n["box"])
        result.append(n)
    return result
