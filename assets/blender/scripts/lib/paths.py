"""Filesystem paths — derived from this file's location, so CWD never matters."""

import os

LIB_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.dirname(LIB_DIR)
BLENDER_DIR = os.path.dirname(SCRIPTS_DIR)  # assets/blender
REPO_ROOT = os.path.dirname(os.path.dirname(BLENDER_DIR))

BLEND_PATH = os.path.join(BLENDER_DIR, "hemsedal-landscape.blend")
EXPORT_DIR = os.path.join(BLENDER_DIR, "export")
RAW_GLB_PATH = os.path.join(EXPORT_DIR, "hemsedal-landscape.raw.glb")
WEB_MODELS_DIR = os.path.join(REPO_ROOT, "websitehemsedal", "public", "models")
