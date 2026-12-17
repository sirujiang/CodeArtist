"""Scene authoring, semantic style routing and native renderers."""

from .api import (
    CapabilityError,
    RenderResult,
    describe,
    list_styles,
    open_surface,
    register_style,
    render_document,
)
from .colors.pipeline import compile_colors
from .export import export_scene
from .scene.draft_forms import add_form_detail, describe_draft_forms, interpret_draft
from .rendering.migrated_native import open_native_canvas, render_native_scene
from .scene.document import RenderJob, Scene
from .scene.painter import SemanticPainter
from .routing.details import describe_detail_enrichment, enrich_surface
from .colors.palette import allocate_style_palette, style_color_model
from .scene.typography import CodeArtistLogo, GlyphAsset, Logo

__version__ = "0.8.1"
__all__ = [
    "Scene",
    "export_scene",
    "RenderJob",
    "compile_colors",
    "render_document",
    "RenderResult",
    "list_styles",
    "describe",
    "open_surface",
    "register_style",
    "CapabilityError",
    "SemanticPainter",
    "open_native_canvas",
    "render_native_scene",
    "allocate_style_palette",
    "style_color_model",
    "interpret_draft",
    "describe_draft_forms",
    "add_form_detail",
    "enrich_surface",
    "describe_detail_enrichment",
    "GlyphAsset",
    "Logo",
    "CodeArtistLogo",
]
