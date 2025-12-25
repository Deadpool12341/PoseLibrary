import os
import math
import subprocess
import time
from datetime import datetime
import functools
from . import config



def create_folder_structure(base_path, folder_dict):
    for category, items in folder_dict.items():
        category_path = os.path.join(base_path, category)
        os.makedirs(category_path, exist_ok=True)
        for item in items:
            item_path = os.path.join(category_path, item)
            os.makedirs(item_path, exist_ok=True)


def folder_structure_to_dictionary(base_dir=config.PROJECT_ROOT):
    folder_dict = {}
    sub_dirnames = os.listdir(base_dir)
    for sub_dirname in sub_dirnames:
        directory = os.path.join(base_dir, sub_dirname)
        folder_dict[sub_dirname] = os.listdir(directory)
    return folder_dict


def getValidPoseFiles(poseDirFiles):
    validPoseFiles = list()
    for fileExtension in config.VALID_EXTENSIONS['File']:
        for poseFile in poseDirFiles:
            if poseFile.endswith(fileExtension):
                validPoseFiles.append(poseFile)

    return validPoseFiles


def getIconImage(poseFile):
    image = ""
    fileExtension = os.path.splitext(poseFile)[-1]
    if fileExtension in config.VALID_EXTENSIONS['File']:
        for imageExtension in config.VALID_EXTENSIONS['Img']:
            imageFile = poseFile.replace(fileExtension, imageExtension)
            if os.path.exists(imageFile):
                image = imageFile

    return image


def getPoseType(poseName):
    # use pose name to determine the type...
    if poseName.startswith("Hand"):
        return "Hand"
    elif poseName.startswith("Face"):
        return "Face"
    else:
        return "Body"


def getPoseFileInformation(poseFilePath):
    """
    Store pose information in a dictionary to save state and sorting info
    :param fullPosePath:
    :return:
    """
    poseName = os.path.splitext(os.path.basename(poseFilePath))[0]
    poseType = getPoseType(poseName)
    createdTime = os.path.getctime(poseFilePath)
    formattedCreatedTime = datetime.fromtimestamp(createdTime).strftime('%m-%d-%Y %I:%M %p')

    modifiedTime = os.path.getmtime(poseFilePath)
    formattedModifiedTime = datetime.fromtimestamp(modifiedTime).strftime('%m-%d-%Y %I:%M %p')

    fileSize = os.path.getsize(poseFilePath)
    fileSizeKb = str(f"{math.ceil(fileSize / 1024)} KB")

    selectedCharPoseInfo = {
        'poseName': poseName,
        'poseType': poseType,
        'fullPath': poseFilePath,
        'imgFile': getIconImage(poseFilePath),
        'cDate': formattedCreatedTime,
        'mDate': formattedModifiedTime,
        'size': fileSizeKb
    }

    return selectedCharPoseInfo


def deleteFile(filepath):
    if os.path.exists(filepath):
        os.remove(filepath)
        print(f"{filepath} has been deleted.")
    else:
        print(f"{filepath} does not exist.")


def renameFile(filepath, newName):
    # Check if the file exists
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"The file '{filepath}' does not exist.")
    directory = os.path.dirname(filepath)
    # get the file extension
    _, extension = os.path.splitext(filepath)
    # construct the new file path
    newFilepath = os.path.join(directory, newName + extension)

    # check if a file with the new name already exists
    if os.path.exists(newFilepath):
        raise FileExistsError(f"A file with the name '{newName + extension}' already exists in the directory.")

    os.rename(filepath, newFilepath)
    print(f"File '{filepath}' has been renamed to '{newFilepath}'.")

# view corresponding pose file in explorer
def revealFile(filepath):
    absolutePath = os.path.abspath(filepath)
    # https://www.geoffchappell.com/studies/windows/shell/explorer/cmdline.htm
    # os.system(f'explorer /select,"{absolutePath}"')
    subprocess.run(["explorer", "/select,", absolutePath])


def timeIt(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"{func.__name__} took {end_time - start_time:.6f} seconds to execute")
        return result

    return wrapper


if __name__ == "__main__":
    print(config.PROJECT_ROOT)
    create_folder_structure(config.PROJECT_ROOT, config.FOLDER_DICT)
