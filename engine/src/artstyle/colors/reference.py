"""Shared aggregate palette observations, without source image access."""
from functools import lru_cache
from .palette import style_color_model

@lru_cache(maxsize=32)
def reference_guide(style):
    m = style_color_model(style)
    return dict(style=style, sampled_palette=m["rgb"], area_weights=m["weights"],
                luminance_quantiles=m["lightness_quantiles"])
