"""Character & 2-bone IK animation module facade."""
from modules.scene_director.renderer import _draw_stickman as draw_stickman, _solve_2bone_ik as solve_2bone_ik

__all__ = ["draw_stickman", "solve_2bone_ik"]
