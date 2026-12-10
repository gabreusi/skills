"""pixkit: layered, multi-method pixel-art toolkit.

Every method writes a Layer (an array of colour-role ids, 0 = empty) into a Piece; the piece
composes the layers back to front and maps roles to colours only at export. See the plugin's DESIGN.md, section 13.
"""
from .roles import Roles
from .layer import Layer, Piece

__all__ = ["Roles", "Layer", "Piece"]
