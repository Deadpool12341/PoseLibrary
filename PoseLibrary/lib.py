import os
import json
import maya.cmds as mc
import maya.api.OpenMaya as om
from . import config
from . import utils

def blendTransformationMatrices(matrix1, matrix2, blend_factor):
    """
    Blends two transformation matrices.

    Args:
        matrix1 (om.MMatrix): The first transformation matrix.
        matrix2 (om.MMatrix): The second transformation matrix.
        blend_factor (float): Blend factor, where 0.0 = matrix1, 1.0 = matrix2.

    Returns:
        om.MMatrix: The resulting blended transformation matrix.
    """
    # Ensure blend_factor is clamped between 0 and 1
    blend_factor = max(0.0, min(1.0, blend_factor))

    # Decompose the matrices
    t1 = om.MTransformationMatrix(matrix1)
    t2 = om.MTransformationMatrix(matrix2)

    # Extract translation, rotation, and scale components
    translation1 = t1.translation(om.MSpace.kWorld)
    translation2 = t2.translation(om.MSpace.kWorld)
    rotation1 = t1.rotation(asQuaternion=True)
    rotation2 = t2.rotation(asQuaternion=True)
    scale1 = t1.scale(om.MSpace.kWorld)
    scale2 = t2.scale(om.MSpace.kWorld)

    # Blend components
    blendedTranslation = translation1 * (1 - blend_factor) + translation2 * blend_factor
    blendedRotation = om.MQuaternion.slerp(rotation1, rotation2, blend_factor) # useful for animation blending
    blendedScale = [s1 * (1 - blend_factor) + s2 * blend_factor for s1, s2 in zip(scale1, scale2)]

    # Recompose into a new transformation matrix
    blended_transform = om.MTransformationMatrix()
    blended_transform.setTranslation(blendedTranslation, om.MSpace.kWorld)
    blended_transform.setRotation(blendedRotation)
    blended_transform.setScale(blendedScale, om.MSpace.kWorld)

    # Convert to MMatrix and return
    return blended_transform.asMatrix()


def getNamespace(node):
    """
    some controls may have namespace
    Args:
        node:
    Returns:
    """
    namespace = None
    if ":" in node:
        namespace = node.split(":")[0]
    return namespace


def getControls(topNode="Controls", selection=False):
    selectedNodes = mc.ls(selection=True)
    if not selectedNodes:
        mc.warning("Please select the chararter in the scene.")
        return []
    selectedNode = selectedNodes[0]
    namespace = getNamespace(selectedNode)
    if namespace:
        topNode = f"{namespace}:{topNode}"

    if not mc.ls(topNode):
        return []

    allChildren = mc.listRelatives(topNode, allDescendents=True, type='transform', fullPath=False) or []

    # only if your controls are .controlType can work!!!
    controls = [ctrl for ctrl in allChildren if
                mc.objExists(ctrl + '.controlType')]

    if selection:
        selected = mc.ls(selection=True)
        controls = [control for control in controls if control in selected]

    return controls


def getPoseData(controls):
    """
    get pose data by each controls
    Args:
        controls: controls in the rig
    Returns: dict{key: controls, value : matrix}
    """
    poseData = dict()
    for control in controls:
        # print(control)
        matrix = mc.xform(control, matrix=True, objectSpace=True, query=True)
        # remove namespace if exists:
        control = control.split(":")[-1]
        poseData[control] = matrix
    return poseData


def applyPose(poseData, selectedControls=None, excludeRootMainControls=False, keyPosedControls=False):
    """
    apply pose data to selected character
    Args:
        poseData: dict{key: controls, value : matrix}
        selectedControls: whether there is selected controls
        excludeRootMainControls:
        keyPosedControls:

    Returns:

    """
    selectedNodes = mc.ls(selection=True)
    if not selectedNodes:
        mc.warning("Please select the chararter in the scene.")
        return
    selectedNode = selectedNodes[0]
    namespace = getNamespace(selectedNode)

    for control, matrix in poseData.items():
        # Apply pose only if the control exists in the scene
        if namespace:
            control = f"{namespace}:{control}"

        if not mc.ls(control):
            continue
        if excludeRootMainControls:
            if "RootControl1" in control or "MainControl1" in control:
                continue
        # Check if applying to all controls or selected controls
        if selectedControls is None or control in selectedControls:
            mc.xform(control, matrix=matrix, objectSpace=True) # apply pose
            if keyPosedControls:
                keyableAttrs = mc.listAttr(control, keyable=True) or []
                for attr in keyableAttrs:
                    mc.setKeyframe(control, attribute=attr)


def poseBlend(srcPoseData, dstPoseData, value):
    """
    blend between current pose to select pose
    Args:
        srcPoseData: dictionary{key: current pose controls, value: matrix in localspace}
        dstPoseData: dictionary{key: select pose data controls, value: matrix in localspace}
        value: Qslider value

    Returns:
    """
    value = value / 100.0
    mc.refresh(suspend=True)
    for control, matrix in srcPoseData.items():
        if not mc.ls(control):
            continue
        srcMatrix = om.MMatrix(matrix)
        if not dstPoseData.get(control.split(":")[-1]):
            continue
        else:
            dstMatrix = om.MMatrix(dstPoseData.get(control.split(":")[-1]))
        # optimization purpose
        if srcMatrix.isEquivalent(dstMatrix, 1e-5):
            continue
        blendedMatrix = blendTransformationMatrices(srcMatrix, dstMatrix, value)
        # Set the blended values back to the control
        sel = om.MSelectionList()
        sel.add(control)
        dagPath = sel.getDagPath(0)
        transformFn = om.MFnTransform(dagPath)
        transformFn.setTransformation(om.MTransformationMatrix(blendedMatrix))
        # mc.xform(control, matrix=blendedMatrix, objectSpace=True)

    mc.refresh(suspend=False)


def writePoseData(filepath, poseData):
    with open(filepath, 'w') as fp:
        json.dump(poseData, fp, ensure_ascii=False, indent=4, sort_keys=True)


def readPoseData(filePath):
    with open(filePath) as fp:
        poseData = json.load(fp)
    return poseData


def getViewportSettings():
    activeView = None
    for panel in mc.getPanel(type='modelPanel'):
        if mc.modelEditor(panel, query=True, activeView=True):
            activeView = panel

    if mc.displayPref(query=True, displayGradient=True):
        backgroundColor = [mc.displayRGBColor('backgroundTop', query=True),
                           mc.displayRGBColor('backgroundBottom', query=True)]
    else:
        backgroundColor = [mc.displayRGBColor('background', query=True)]

    for flag in config.THUMBNAIL_VIEWPORT_FLAGS.keys():
        config.THUMBNAIL_VIEWPORT_FLAGS[flag] = eval(f'mc.modelEditor("{activeView}", q=True, {flag}=True)')

    for attr in config.RENDERING_GLOBALS.keys():
        config.RENDERING_GLOBALS[attr] = mc.getAttr(attr)

    return activeView, backgroundColor


def restoreViewportSettings(activeView, backgroundColor):
    if len(backgroundColor) > 1:
        mc.displayPref(displayGradient=True)
        mc.displayRGBColor('backgroundTop', backgroundColor[0][0], backgroundColor[0][1], backgroundColor[0][2])
        mc.displayRGBColor('backgroundBottom', backgroundColor[1][0], backgroundColor[1][1], backgroundColor[1][2])
    else:
        mc.displayRGBColor('background', backgroundColor[0][0], backgroundColor[0][1], backgroundColor[0][2])

    modelEditorFlagArguments = ', '.join(f'{flag}={state}' for flag, state in config.THUMBNAIL_VIEWPORT_FLAGS.items())
    eval(f'mc.modelEditor("{activeView}", e=True, {modelEditorFlagArguments})')

    for attr, value in config.RENDERING_GLOBALS.items():
        mc.setAttr(attr, value)


def createThumbnailFromCurrentView(poseName, poseDir, fileType="png"):
    activeView, backgroundColor = getViewportSettings()

    mc.modelEditor(activeView, edit=True, allObjects=False, polymeshes=True, pluginShapes=True, grid=True,
                   displayTextures=True)
    # for antialiasing
    mc.setAttr('hardwareRenderingGlobals.ssaoEnable', True)
    mc.setAttr('hardwareRenderingGlobals.multiSampleEnable', True)
    mc.setAttr('hardwareRenderingGlobals.multiSampleCount', 8)
    mc.displayPref(displayGradient=False)
    mc.displayRGBColor('background', 0.295, 0.295, 0.295)
    thumbnailPath = os.path.join(poseDir, f'{poseName}.{fileType}')
    mc.playblast(format="image", completeFilename=thumbnailPath, frame=(mc.currentTime(query=True)),
                 forceOverwrite=True, sequenceTime=False, clearCache=True, viewer=False,
                 showOrnaments=False, percent=100, compression=fileType, quality=100)

    restoreViewportSettings(activeView, backgroundColor)
