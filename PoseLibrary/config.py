import os

# update the project root...
PROJECT_ROOT = os.path.join(os.path.dirname(os.path.normpath(__file__)), "project_titan")
ICON_DIR = os.path.join(os.path.dirname(os.path.normpath(__file__)), "icons")
DOCUMENT_DIR = os.path.join(os.environ['USERPROFILE'], 'Documents')

FOLDER_DICT = {
    "bosses": ["Sephiroth", "GLaDOS", "Ganondorf", "Bowser", "Vaas Montenegro"],
    "hero": ["Mario", "Link", "Master Chief", "Lara Croft", "Geralt of Rivia"],
    "minibosses": ["Big Daddy", "Guardian Ape", "The Pursuer", "Mini Lynels", "Metal Gear RAY"],
    "npcs": ["Alyx Vance", "Ellie", "Garrus Vakarian", "Claptrap", "Solaire of Astora"],
    "props": ["Health Pack", "Ammo Crate", "Keycard", "Treasure Chest", "Explosive Barrel"],
    "wildlife": ["Wolves", "Deer", "Rabbits", "Birds", "Fish"]
}

VALID_EXTENSIONS = {
    'File': ['.pose', '.json'],
    'Img': ['.tga', '.jpg', '.jpeg', '.gif', '.png']
}

THUMBNAIL_VIEWPORT_FLAGS = {
    'nurbsCurves': False,
    'nurbsSurfaces': False,
    'polymeshes': False,
    'subdivSurfaces': False,
    'planes': False,
    'lights': False,
    'cameras': False,
    'controlVertices': False,
    'hulls': False,
    'joints': False,
    'ikHandles': False,
    'deformers': False,
    'dynamics': False,
    'fluids': False,
    'hairSystems': False,
    'follicles': False,
    'nCloths': False,
    'nParticles': False,
    'nRigids': False,
    'dynamicConstraints': False,
    'locators': False,
    'manipulators': False,
    'dimensions': False,
    'handles': False,
    'pivots': False,
    'textures': False,
    'strokes': False,
    'pluginShapes': False,
    'grid': False,
    'displayTextures': False
}

RENDERING_GLOBALS = {
    'hardwareRenderingGlobals.ssaoEnable': False,
    'hardwareRenderingGlobals.multiSampleEnable': False,
    'hardwareRenderingGlobals.multiSampleCount': 8
}

SORTING_OPTIONS = {
    'Name (A-Z)': {'key': 'name', 'reverse': False},
    'Name (Z-A)': {'key': 'name', 'reverse': True},
    'Date Created (oldest first)': {'key': 'cDate', 'reverse': False},
    'Date Created (newest first)': {'key': 'cDate', 'reverse': True},
    'Date Modified (oldest first)': {'key': 'mDate', 'reverse': False},
    'Date Modified (newest first)': {'key': 'mDate', 'reverse': True}
}
