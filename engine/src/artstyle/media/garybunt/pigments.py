from PIL import ImageColor
def resolve_color(role,style):
 return ImageColor.getrgb(style["palette"][role])
