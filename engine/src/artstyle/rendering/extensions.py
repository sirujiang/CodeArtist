"""Adapters for independently authored native media; no common raster style filter."""

import copy
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .backends import NativeBase
from ..core.contracts import seed_for
from ..core.geometry import ellipse_points, footprint


class ExtensionBackend(NativeBase):
    def __init__(self, profile, size, seed):
        super().__init__(profile, size, seed)
        self.sid = profile["id"]
        self.image = Image.new("RGB", size, self.rgb("paper"))
        if profile.get("pigment_format") == "hex":
            self.style["palette"] = {
                k: "#%02x%02x%02x" % tuple(v) if not isinstance(v, str) else v
                for k, v in self.style["palette"].items()
            }
        if self.sid == "riona":
            self.canvas = np.asarray(self.image, dtype=float).copy()
            self.height_canvas = np.zeros((size[1], size[0]), dtype=np.float32)
            self.emission_canvas = np.zeros((size[1], size[0], 3), dtype=np.float32)

    def _points(self, op):
        return ellipse_points(op["box"]) if op["kind"] == "ellipse" else op["points"]

    def _guide(self, points):
        w, h = self.size
        xy = np.array(points) * [w, h]
        x0 = max(0, int(xy[:, 0].min()))
        y0 = max(0, int(xy[:, 1].min()))
        x1 = min(w, int(math.ceil(xy[:, 0].max())) + 1)
        y1 = min(h, int(math.ceil(xy[:, 1].max())) + 1)
        if x1 <= x0 or y1 <= y0:
            return None
        mask = Image.new("L", (x1 - x0, y1 - y0))
        ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in xy], fill=255)
        yy, xx = np.nonzero(np.asarray(mask))
        return (xx + x0, yy + y0, (x0, y0, x1, y1))

    def _riona_depth_dabs(self, points, role, depth, opacity, rng):
        """Opt-in pigment discs: depth 0 is near, 1 is far (not emission)."""
        w, h = self.size
        scale = w / 640.0
        blur = (0.75 + 4.8 * depth * depth) * scale
        pad = int(math.ceil(blur * 3 + 2))
        xy = np.asarray(points) * [w, h]
        x0 = max(0, int(np.floor(xy[:, 0].min())) - pad)
        y0 = max(0, int(np.floor(xy[:, 1].min())) - pad)
        x1 = min(w, int(np.ceil(xy[:, 0].max())) + pad + 1)
        y1 = min(h, int(np.ceil(xy[:, 1].max())) + pad + 1)
        if x1 <= x0 or y1 <= y0:
            return
        size = (x1-x0, y1-y0)
        mask = Image.new("L", size)
        ImageDraw.Draw(mask).polygon([(x-x0,y-y0) for x,y in xy], fill=255)
        ys, xs = np.nonzero(np.asarray(mask))
        if not len(xs):
            return
        rgb = np.asarray(self.brush.resolve_color(role, self.style))
        paint = Image.new("RGB", size, tuple(np.clip(rgb,0,255).astype(int)))
        draw = ImageDraw.Draw(paint)
        radius = max(1.2*scale, min(8*scale, min(np.ptp(xy[:,0]),np.ptp(xy[:,1]))*.24))
        count = min(1500, max(1,int(len(xs)/(radius*radius*1.6))))
        for _ in range(count):
            k = rng.randrange(len(xs)); x,y = int(xs[k]),int(ys[k])
            rad = radius*rng.uniform(.6,1.35)
            color = tuple(np.clip(rgb*rng.uniform(.93,1.07),0,255).astype(int))
            draw.ellipse((x-rad,y-rad,x+rad,y+rad),fill=color)
        # Blur premultiplied pigment and coverage separately to avoid dark fringes.
        alpha = np.asarray(mask,dtype=np.float32)/255
        premult = np.asarray(paint,dtype=np.float32)*alpha[:,:,None]
        channels = [np.asarray(Image.fromarray(premult[:,:,c].astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)),dtype=float) for c in range(3)]
        a = np.asarray(mask.filter(ImageFilter.GaussianBlur(blur)),dtype=float)/255
        patch = self.canvas[y0:y1,x0:x1]
        patch[:] = patch*(1-a[:,:,None]*opacity)+np.stack(channels,axis=2)*opacity
        self.height_canvas[y0:y1,x0:x1] *= 1-a*opacity
        self.emission_canvas[y0:y1,x0:x1] *= 1-a[:,:,None]*opacity

    def _riona_round_stroke(self, op, pts, role, stroke, rng, ng):
        """Overlapping circular oil stamps along paths or scan-line fill strokes."""
        w, h = self.size
        xy = np.asarray(pts, dtype=float) * [w, h]
        scale = w / 960.0
        opacity = float(op.get("options", {}).get("opacity", 1.0))
        if stroke:
            radius = max(.48, float(op.get("width", 2))*w/2000)
        else:
            radius = max(.8, min(8.0*scale, float(np.min(np.ptp(xy,axis=0)))*.22))
        pad = int(math.ceil(radius*2))+2
        x0=max(0,int(xy[:,0].min())-pad); y0=max(0,int(xy[:,1].min())-pad)
        x1=min(w,int(xy[:,0].max())+pad+1); y1=min(h,int(xy[:,1].max())+pad+1)
        if x1<=x0 or y1<=y0:return
        pw,ph=x1-x0,y1-y0
        local=xy-[x0,y0]
        mask=Image.new("L",(pw,ph)); md=ImageDraw.Draw(mask)
        centers=[]
        if stroke:
            for a,b in zip(local[:-1],local[1:]):
                length=float(np.linalg.norm(b-a))
                steps=max(1,int(math.ceil(length/max(.45,radius*.65))))
                centers.extend(a+(b-a)*u for u in np.linspace(0,1,steps+1))
            md.line([tuple(p) for p in local],fill=255,width=max(1,round(radius*2)))
            for cx,cy in (local[0],local[-1]):md.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=255)
        else:
            md.polygon([tuple(p) for p in local],fill=255)
            arr=np.asarray(mask)
            # Rows form continuous strokes, never a random scatter of discs.
            for row,y in enumerate(np.arange(max(0,local[:,1].min()),min(ph,local[:,1].max()+1),max(1,radius*1.15))):
                xs=np.flatnonzero(arr[min(ph-1,int(y))])
                if not len(xs):continue
                positions=np.arange(xs[0],xs[-1]+1,max(.8,radius*.65))
                if row%2:positions=positions[::-1]
                centers.extend((x,y) for x in positions if arr[int(y),min(pw-1,int(x))])
        before=self.canvas[y0:y1,x0:x1].copy()
        paint=before.copy(); relief=np.zeros((ph,pw),dtype=np.float32)
        for cx,cy in centers:
            self.brush.paint_node(paint,dict(kind="spot",at=[cx/pw,cy/ph],
                radius=radius/pw,aspect=1,role=role,rim=True,soft_oil=True,
                softness=.085,opacity=.78,angle=-.30),self.style,ng,height_canvas=relief)
        alpha=np.asarray(mask.filter(ImageFilter.GaussianBlur(max(.3,radius*.15))),dtype=float)/255*opacity
        self.canvas[y0:y1,x0:x1]=before+(paint-before)*alpha[:,:,None]
        self.height_canvas[y0:y1,x0:x1]=self.height_canvas[y0:y1,x0:x1]*(1-alpha)+np.minimum(relief,.7)*alpha
        self.emission_canvas[y0:y1,x0:x1]*=1-alpha[:,:,None]

    def _riona_classic_dabs(self, op, pts, role, stroke, rng, ng):
        """Original video-skill small loaded discs over a continuous wet base."""
        from ..media.riona.classic_marks import paint_node
        w,h=self.size
        if stroke:
            pts=footprint(pts,self.size,op.get("width",2)*w/1000,[.7,1,.7])
        guide=self._guide(pts)
        if guide is None:return
        xs,ys,box=guide
        if not len(xs):return
        minor=min(box[2]-box[0],box[3]-box[1])
        opts=op.get("options",{})
        opacity=float(opts.get("opacity",1))
        if opacity<=0:return
        coverage=float(opts.get("coverage",1.25))
        before=self.canvas.copy() if opacity<1 else None
        style=copy.deepcopy(self.style)
        config = style.get('object_brush', {})
        style['oil_dab'].update({key: config[key] for key in
            ('opacity','edge_softness','bristle_relief','pigment_load','rim') if key in config})
        # Use the current ROI implementation for the continuous base;
        # the individual circular marks are the original implementation.
        self.brush.paint_node(self.canvas,dict(kind='mass',points=pts,role=role,
            opacity=.92,softness=min(.0015,minor/w*.03)),style,ng)
        radius=float(config.get('radius_scale', 1.2))*max(.7,min(6*w/1200,minor*.19))
        count=max(1,int(len(xs)*coverage/(math.pi*radius**2))) if coverage else 0
        for _ in range(count):
            k=rng.randrange(len(xs))
            paint_node(self.canvas,dict(kind='spot',at=[xs[k]/w,ys[k]/h],
                radius=radius/w,role=role,opacity=.8,rim=True),style,ng)
        if before is not None:self.canvas[:]=before+(self.canvas-before)*opacity
        self.emission_canvas[ys,xs]*=1-opacity

    def _apply_riona(self, op, role, pts, stroke, opts, rng, ng):
        from ..core.cv import distance_transform_l2
        from ..media._brush_physics import (
            contour_flow_field,
            deposit_strokes,
            flow_bristle_wash,
            hsv_harmonize_family,
            paint_oil_multizone,
            soft_underpaint_mask,
            volumetric_form_field,
        )

        w, h = self.size
        width = op.get("width", 2)
        if stroke:
            pts = footprint(pts, self.size, width * w / 1000.0, [0.7, 1.0, 0.7])
        guide = self._guide(pts)
        if guide is None:
            return
        xs, ys, box = guide
        if not len(xs):
            return
        x0, y0, x1, y1 = box
        bw = max(1, x1 - x0)
        bh = max(1, y1 - y0)
        minor = min(bw, bh)

        opacity = opts.get("opacity", 1.0)
        coverage = opts.get("coverage", 1.25)
        appearance = op.get("appearance")
        surface = (appearance or {}).get("surface")
        emission = appearance is None or appearance["emission"]
        is_bg_wall = (
            not stroke
            and surface == "architecture"
            and ((appearance or {}).get("background_wall") or
                 (bw >= w * 0.78 and bh >= h * 0.30 and y0 <= h * 0.14))
        )
        is_sky_band = (
            (surface == "sky" and not stroke and (bool((appearance or {}).get("sky_extent")) or (bw >= w * 0.55 and bh >= h * 0.10)))
            or is_bg_wall
            or (
                surface is None
                and not stroke
                and bw >= w * 0.72
                and 12 <= bh <= h * 0.30
                and y0 < h * 0.62
            )
        )
        default_soft = 0.0022 if is_sky_band else min(0.0014, minor / w * 0.022)
        softness = opts.get("softness", default_soft)
        for name, value, limit in [
            ("opacity", opacity, 1),
            ("coverage", coverage, 8),
            ("softness", softness, 0.1),
        ]:
            if (
                not isinstance(value, (int, float))
                or not math.isfinite(value)
                or (not 0 <= value <= limit)
            ):
                raise ValueError(f"riona {name} must be finite in [0,{limit}]")
        if opacity == 0:
            return
        if (appearance or {}).get("soft_accent") and not stroke:
            # A single subdued pigment disc, not an emissive light or tiled texture.
            self.brush.paint_node(self.canvas, dict(
                kind="spot", at=[(x0+x1)*.5/w,(y0+y1)*.5/h],
                radius=bw*.48/w, aspect=bh/max(1,bw), role=role,
                rim=True, soft_oil=True, softness=.10, opacity=opacity*.94,
                angle=rng.uniform(-.65,.65)), self.style, ng,
                height_canvas=self.height_canvas)
            return

        if (appearance or {}).get("dab_depth") is not None and not is_sky_band and surface != "graphic":
            self._riona_depth_dabs(pts, role, float(appearance["dab_depth"]), opacity, rng)
            return

        before = self.canvas.copy() if opacity < 1 else None
        before_h = self.height_canvas.copy() if opacity < 1 else None

        if opts.get("lettering", False):
            region = self.canvas[y0:y1, x0:x1]
            local = [[(u * w - x0) / bw, (v * h - y0) / bh] for u, v in pts]
            self.brush.paint_node(
                region,
                dict(kind="mass", points=local, role=role, opacity=0.96, softness=0),
                self.style,
                ng,
            )
            guide_mask = np.zeros((bh + 2, bw + 2), np.uint8)
            guide_mask[ys - y0 + 1, xs - x0 + 1] = 1
            distance = distance_transform_l2(guide_mask)[1:-1, 1:-1]
            for _ in range(max(1, int(len(xs) * coverage / 3)) if coverage else 0):
                k = rng.randrange(len(xs))
                xx, yy = xs[k] - x0, ys[k] - y0
                radius = max(0.3, min(1.35, float(distance[yy, xx]) * 0.38))
                self.brush.paint_node(
                    region,
                    dict(
                        kind="spot",
                        at=[(xx + 0.5) / bw, (yy + 0.5) / bh],
                        radius=radius / bw,
                        role=role,
                        opacity=0.8,
                        rim=True,
                    ),
                    self.style,
                    ng,
                )
            if before is not None:
                self.canvas[:] = before + (self.canvas - before) * opacity
            return

        rgb = self.brush.resolve_color(role, self.style)
        lum = (rgb[0] * 0.299 + rgb[1] * 0.587 + rgb[2] * 0.114) / 255.0
        low_id = str(op.get("id", "")).lower() if appearance is None else ""
        aspect_ratio = bw / float(bh)
        is_bokeh_orb = (
            emission
            and not stroke
            and 0.60 <= aspect_ratio <= 1.65
            and 4 <= minor <= w * 0.28
            and (
                appearance is not None
                or (
                    lum >= 0.48
                    and any(
                        tok in low_id
                        for tok in (
                            "sun",
                            "moon",
                            "lamp",
                            "bokeh",
                            "halo",
                            "glow",
                            "light",
                            "knob",
                            "flame",
                            "star",
                        )
                    )
                    and not any(
                        tok in low_id
                        for tok in (
                            "groove",
                            "wheel",
                            "disc",
                            "hole",
                            "label",
                            "arm",
                            "cw",
                            "bumper",
                            "rim",
                            "hub",
                            "windshield",
                        )
                    )
                )
            )
        )

        # 1. Multi-layer Optical Lens Bokeh Bloom under luminous orbs
        if is_bokeh_orb:
            cx_n = (x0 + x1) * 0.5 / w
            cy_n = (y0 + y1) * 0.5 / h
            rad_n = max(bw, bh) * 0.5 / w
            for scale_r, op_b in [(1.85, 0.14), (1.38, 0.24)]:
                self.brush.paint_node(
                    self.canvas,
                    dict(
                        kind="spot",
                        at=[cx_n, cy_n],
                        radius=rad_n * scale_r,
                        aspect=bh / float(bw),
                        role=role,
                        opacity=op_b,
                        softness=0.48,
                        rim=False,
                    ),
                    self.style,
                    ng,
                )

        # 2. Clean painterly oil underpainting (crisp silhouettes — NEVER blurry low-res JPEG edges!)
        is_full_bleed = bw >= w * 0.92 and bh >= h * 0.35
        under_soft = 0.0012 if is_sky_band else min(0.0009, minor / w * 0.012)
        is_lit_window = (
            emission
            and not stroke
            and surface == "architecture"
            and lum >= 0.56
            and 2 <= minor <= w * 0.048
            and 0.45 <= aspect_ratio <= 2.2
        )
        # Signature Riona Buthello crisp impasto circular bokeh discs on lights & lit windows (matching the style study!)
        if is_bokeh_orb or is_lit_window:
            cx_n = (x0 + x1) * 0.5 / w
            cy_n = (y0 + y1) * 0.5 / h
            rad_n = max(2.2, min(14.0 * max(0.4, w / 960.0), max(bw, bh) * 0.62)) / w
            # Soft translucent outer optical bokeh disc
            self.brush.paint_node(
                self.canvas,
                dict(
                    kind="spot",
                    at=[cx_n, cy_n],
                    radius=rad_n * 1.55,
                    role=role,
                    opacity=0.22 * float(opacity),
                    softness=0.28,
                    rim=False,
                ),
                self.style,
                ng,
            )
            # Crisp impasto-ridged circular oil bokeh disc (with internal brush grooves & specular rim!)
            self.brush.paint_node(
                self.canvas,
                dict(
                    kind="spot",
                    at=[cx_n, cy_n],
                    radius=rad_n,
                    role=role,
                    opacity=min(0.95, 0.88 * float(opacity)),
                    rim=True,
                    bokeh=True,
                    angle=rng.uniform(-0.8, 0.8),
                ),
                self.style,
                ng,
                height_canvas=self.height_canvas,
            )
            self.emission_canvas[ys, xs] = rgb * float(opacity)
            if before is not None:
                self.canvas[:] = before + (self.canvas - before) * opacity
                self.height_canvas[:] = before_h + (self.height_canvas - before_h) * opacity
            return

        self.brush.paint_node(
            self.canvas,
            dict(
                kind="mass",
                points=pts,
                role=role,
                opacity=0.98 if (is_sky_band or is_full_bleed) else 0.96,
                softness=under_soft,
            ),
            self.style,
            ng,
        )
        if coverage > 0 and minor >= 3:
            res_scale = max(0.35, min(1.5, w / 960.0))
            s_hi = min(
                (22.0 if is_sky_band else 16.0) * res_scale,
                max(2.6, minor * (0.65 if is_sky_band else 0.48)),
            )
            s_lo = max(2.0, s_hi * 0.52)
            w_hi = min(
                6.5 * res_scale,
                max(1.4, s_hi * (0.28 if is_sky_band else 0.38)),
            )

            pad = 0 if (is_sky_band or is_full_bleed) else max(2, min(10, int(s_hi * 0.62) + 2))
            px0, py0 = max(0, x0 - pad), max(0, y0 - pad)
            px1, py1 = min(w, x1 + pad), min(h, y1 + pad)
            pw, ph = px1 - px0, py1 - py0

            pad_mask = Image.new("L", (pw, ph), 0)
            ImageDraw.Draw(pad_mask).polygon(
                [(u * w - px0, v * h - py0) for u, v in pts], fill=255
            )
            mask_u8 = np.asarray(pad_mask, dtype=np.uint8)
            ys_loc, xs_loc = np.nonzero(mask_u8 >= 64)
            if len(xs_loc) > 6:
                if is_sky_band:
                    angles, _, nx, ny = contour_flow_field(
                        mask_u8, default_angle=0.0, smooth_px=max(2.0, minor * 0.14)
                    )
                    shade = np.clip(ny * (-0.38), -1.0, 1.0)
                    bounce = np.zeros_like(shade)
                else:
                    if stroke or bw > bh * 1.6 or bh > bw * 1.6:
                        arr = np.asarray(pts, dtype=float) * [w, h]
                        c_m = arr - arr.mean(axis=0)
                        vals, vecs = np.linalg.eigh((c_m.T @ c_m) / max(1, len(arr)))
                        vx, vy = vecs[:, int(np.argmax(vals))]
                        def_ang = float(math.atan2(vy, vx))
                    else:
                        def_ang = -0.25
                    angles, shade, bounce, _ = volumetric_form_field(
                        mask_u8,
                        default_angle=def_ang,
                        smooth_px=max(1.5, min(5.5, minor * 0.16)),
                        light_vec=(-0.36, -0.76),
                    )

                live_rgb = self.canvas[py0:py1, px0:px1].astype(np.float32).copy()
                live_h = self.height_canvas[py0:py1, px0:px1].copy()

                washed, wash_h = flow_bristle_wash(
                    live_rgb,
                    angles,
                    ng,
                    steps=8 if is_sky_band else 5,
                    bristle_scale=1.6 * res_scale if is_sky_band else max(0.8, min(1.4 * res_scale, minor * 0.06)),
                    color_jitter=2.2 if is_sky_band else 4.2,
                    ridge_strength=0.05 if is_sky_band else 0.12,
                )
                soft_core = (
                    np.asarray(pad_mask, dtype=np.float32) / 255.0
                    if (is_sky_band or is_full_bleed)
                    else np.asarray(pad_mask.filter(ImageFilter.GaussianBlur(0.35)), dtype=np.float32) / 255.0
                )
                live_rgb = (
                    live_rgb * (1.0 - soft_core[:, :, None])
                    + washed * soft_core[:, :, None]
                )
                live_h = (
                    live_h * (1.0 - soft_core * 0.14)
                    + wash_h * soft_core * 0.35
                )

                # Authentic Riona Buthello velvety oil-on-linen glaze (matching the style study: silky luminous gradients + fine linen tooth!)
                pal_arr = hsv_harmonize_family(
                    rgb,
                    shadow_hue=220.0 if is_sky_band else 276.0,
                    hilite_hue=44.0,
                    hue_pull=0.12 if is_sky_band else 0.16,
                    value_span=0.05 if is_sky_band else (0.09 if lum > 0.20 else 0.06),
                    sat_shadow_boost=0.02,
                    sat_hilite_shift=-0.02,
                    hue_spread=3.5 if is_sky_band else 5.5,
                )

                if is_sky_band:
                    yn_s = np.linspace(0.0, 1.0, ph, dtype=np.float32)[:, None, None]
                    sky_extent = (appearance or {}).get("sky_extent")
                    if sky_extent and not is_bg_wall:
                        top, bottom = sky_extent
                        yn_s = np.clip((np.arange(py0, py1, dtype=np.float32) / h - top) / max(1e-6, bottom-top), 0, 1)[:,None,None]
                    if is_bg_wall:
                        # Full-canvas wall backplates are usually occluded below
                        # the horizon. Place the bounce in the visible upper room.
                        yn_s = np.clip((np.arange(py0, py1, dtype=np.float32) / h) / 0.60, 0, 1)[:, None, None]
                        # Keep the selected wall hue; model depth with value only.
                        base_c = rgb.astype(np.float32)[None, None, :]
                        top_c = np.clip(base_c * 0.90, 0, 255)
                        mid_c = base_c
                        bot_c = np.clip(base_c * 1.08, 0, 255)
                        grad = np.where(
                            yn_s < 0.50,
                            top_c * (1.0 - yn_s / 0.50) + mid_c * (yn_s / 0.50),
                            mid_c * (1.0 - (yn_s - 0.50) / 0.50) + bot_c * ((yn_s - 0.50) / 0.50),
                        )
                        live_rgb = live_rgb * 0.14 + grad * 0.86
                    else:
                        # Iconic Riona Buthello outdoor sunset light-scatter gradient (matching the style study!)
                        c_top = np.array([28.0, 114.0, 136.0], dtype=np.float32)[None, None, :]
                        c_mid = np.array([158.0, 212.0, 202.0], dtype=np.float32)[None, None, :]
                        c_gold = np.array([252.0, 224.0, 140.0], dtype=np.float32)[None, None, :]
                        c_coral = np.array([242.0, 122.0, 74.0], dtype=np.float32)[None, None, :]
                        grad = np.where(
                            yn_s < 0.44,
                            c_top * (1.0 - yn_s / 0.44) + c_mid * (yn_s / 0.44),
                            np.where(
                                yn_s < 0.76,
                                c_mid * (1.0 - (yn_s - 0.44) / 0.32) + c_gold * ((yn_s - 0.44) / 0.32),
                                c_gold * (1.0 - (yn_s - 0.76) / 0.24) + c_coral * ((yn_s - 0.76) / 0.24),
                            ),
                        )
                        live_rgb = grad if sky_extent else live_rgb * 0.18 + grad * 0.82
                else:
                    # Crisp-edged velvety oil-on-linen modeling (clean contours, subtle internal glazing)
                    st_count = max(14, min(2200, int(len(xs_loc) * coverage / max(5.5, (s_lo * w_hi * 0.55)))))
                    deposit_strokes(
                        live_rgb,
                        live_h,
                        xs_loc,
                        ys_loc,
                        pal_arr,
                        angles,
                        ng,
                        count=st_count,
                        length_range=(s_lo, s_hi),
                        width_range=(max(1.2, w_hi * 0.55), w_hi),
                        style_mode="wash" if minor >= 10 else "filbert",
                        angle_jitter=0.12,
                        opacity_range=(0.20, 0.44),
                        height_gain=0.10,
                        shade_map=shade * 0.65,
                        bounce_map=bounce * 0.40,
                        form_contrast=10.0,
                        hsv_jitter=(3.2, 0.025, 0.02),
                    )
                    live_rgb = (
                        self.canvas[py0:py1, px0:px1].astype(np.float32) * (1.0 - soft_core[:, :, None])
                        + live_rgb * soft_core[:, :, None]
                    )

                if is_sky_band:
                    # A continuous light field, clipped to geometry. Do not carry
                    # per-polygon bristle relief into a smooth background.
                    original = self.canvas[py0:py1, px0:px1]
                    live_rgb = original * (1.0 - soft_core[:, :, None]) + live_rgb * soft_core[:, :, None]
                    live_h *= 1.0 - soft_core * 0.95
                self.canvas[py0:py1, px0:px1] = np.clip(live_rgb, 0.0, 255.0)
                self.height_canvas[py0:py1, px0:px1] = live_h

                # Signature Riona Buthello luminous circular impasto bokeh orbs along the lower twilight horizon!
                if surface == "sky" and not (appearance or {}).get("sky_extent") and bh >= h * 0.28 and not getattr(self, "_riona_horizon_bokeh", False):
                    self._riona_horizon_bokeh = True
                    bokeh_roles = ["coral", "gold", "amber", "red", "cyan", "ivory", "green"]
                    b_rng = random.Random(self.seed + 709)
                    for b_i in range(9):
                        bx_n = (0.06 + (b_i + b_rng.uniform(-0.25, 0.25)) / 9.0 * 0.88)
                        by_n = (py0 + ph * b_rng.uniform(0.76, 0.94)) / h
                        brad_n = b_rng.uniform(0.011, 0.020)
                        b_role = bokeh_roles[b_i % len(bokeh_roles)]
                        # Soft overlapping background bokeh disc
                        self.brush.paint_node(
                            self.canvas,
                            dict(kind="spot", at=[bx_n, by_n], radius=brad_n * 1.45, role=b_role, opacity=0.22, softness=0.26, rim=False),
                            self.style,
                            ng,
                        )
                        # Crisp impasto-ridged Riona bokeh orb
                        self.brush.paint_node(
                            self.canvas,
                            dict(kind="spot", at=[bx_n, by_n], radius=brad_n, role=b_role, opacity=0.72, rim=True, bokeh=True, angle=b_rng.uniform(-0.9, 0.9)),
                            self.style,
                            ng,
                            height_canvas=self.height_canvas,
                        )

        if opacity >= 0.55 and not is_sky_band:
            self.emission_canvas[ys, xs] *= (1.0 - float(opacity))

        # 3. Signature Riona Buthello Bokeh Beads on luminous orbs
        if is_bokeh_orb:
            max_rad = max(1.2, min(7.5 * w / 1200.0, minor * 0.28))
            b_count = max(8, min(220, int(len(xs) / max(6.0, max_rad * max_rad * 0.9))))
            for _ in range(b_count):
                k = rng.randrange(len(xs))
                rad = rng.uniform(max(0.8, max_rad * 0.35), max_rad)
                self.brush.paint_node(
                    self.canvas,
                    dict(
                        kind="spot",
                        at=[xs[k] / w, ys[k] / h],
                        radius=rad / w,
                        role=role,
                        opacity=rng.uniform(0.32, 0.68),
                        rim=True,
                        softness=0.22,
                    ),
                    self.style,
                    ng,
                )

        if before is not None:
            self.canvas[:] = before + (self.canvas - before) * opacity
            self.height_canvas[:] = before_h + (self.height_canvas - before_h) * opacity

    def apply(self, op):
        sid = self.sid
        opts = copy.deepcopy(op.get("options", {}))
        role = self.pigment(op.get("pigment", "primary"))
        pts = self._points(op)
        stroke = op["kind"] == "stroke"
        w, h = self.size
        seed = seed_for(self.seed, op["id"])
        rng = random.Random(seed)
        ng = np.random.default_rng(seed)
        width = op.get("width", 2)
        if sid == "riona" and stroke and op.get("appearance", {}).get("emission"):
            # Emissive tubing is continuous; dotted oil stamps break neon letters.
            tube=footprint(pts,self.size,width*w/1000,[1,1,1])
            self.brush.paint_node(self.canvas,dict(kind="mass",points=tube,role=role,
                opacity=opts.get("opacity",1),softness=.0005),self.style,ng)
            guide=self._guide(tube)
            if guide is not None:
                xs,ys,_=guide
                rgb=self.brush.resolve_color(role,self.style)
                # HDR light energy survives the bloom convolution of thin tubes.
                strength=op['appearance'].get('emission_strength',1.0)
                self.emission_canvas[ys,xs]=rgb*opts.get("opacity",1)*3.2*strength
                self.canvas[ys,xs]=np.minimum(255,rgb*(1-.35*strength)+90*strength)
            return
        if (sid == "riona" and (op.get("appearance", {}).get("classic_dabs") or
                (self.style.get("object_brush", {}).get("mode") == "classic_dabs"
                 and not any(op.get("appearance", {}).get(key) for key in
                             ("round_stroke", "soft_accent"))
                 and op.get("appearance", {}).get("dab_depth") is None))
                and op.get("appearance", {}).get("surface") not in ("sky", "graphic")
                and not op.get("appearance", {}).get("background_wall")):
            self._riona_classic_dabs(op, pts, role, stroke, rng, ng)
            return
        if (sid == "riona" and op.get("appearance", {}).get("round_stroke")
                and op.get("appearance", {}).get("surface") not in ("sky", "graphic")
                and not op.get("appearance", {}).get("background_wall")):
            self._riona_round_stroke(op, pts, role, stroke, rng, ng)
            return
        if sid == "catherinecordasco":
            node = dict(
                id=op["id"],
                kind="path" if stroke else "region",
                role=role,
                points=pts,
                **opts,
            )
            if stroke:
                node["width"] = width * 1.2
            for n in self.layout.build_layout(
                {"schema": "paint.flat-oil.v1", "nodes": [node]}, self.size
            ):
                self.brush.paint_node(self.image, n, self.style, rng)
        elif sid == "riona":
            self._apply_riona(op, role, pts, stroke, opts, rng, ng)
        else:
            raise ValueError("No adapter: " + sid)

    def snapshot(self):
        if self.sid == "riona":
            a = self.canvas.copy()
            # Optical lens halation ONLY from genuine light sources & lit windows (never the white pelican!)
            if np.any(self.emission_canvas > 1.0):
                w, h = self.size
                res_s = max(0.4, min(1.5, w / 960.0))
                em_peak = max(1.0, float(self.emission_canvas.max()) / 255.0)
                em_im = Image.fromarray(np.uint8(np.clip(self.emission_canvas / em_peak, 0, 255)))
                bloom_wide = np.asarray(em_im.filter(ImageFilter.GaussianBlur(max(4.0, 14.0 * res_s))), dtype=np.float32)
                bloom_tight = np.asarray(em_im.filter(ImageFilter.GaussianBlur(max(1.8, 5.0 * res_s))), dtype=np.float32)
                a = a + (bloom_wide * 0.72 + bloom_tight * 0.55) * em_peak
            a = np.clip(a, 0.0, 255.0)
            self.brush.substrate(
                a, self.style, np.random.default_rng(self.seed), height_canvas=self.height_canvas
            )
            return Image.fromarray(np.uint8(np.clip(a, 0, 255)))
        return self.image.copy()
