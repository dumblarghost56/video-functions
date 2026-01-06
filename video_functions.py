import os
import cv2
import numpy as np
import re 
from pathlib import Path
from dotenv import load_dotenv

def isVideo(filename):
  regex = re.compile(r"\.(mp4)$")
  return regex.search(filename) != None


def create_grid_from_video(
    images: list,
    rows: int,
    cols: int,
    video_width: int,
    video_height: int
):
    assert len(images) <= rows * cols, "Más imágenes que celdas"

    cell_w = video_width // cols
    cell_h = video_height // rows

    grid = np.zeros((video_height, video_width, 3), dtype=np.uint8)

    for idx, img in enumerate(images):
        r = idx // cols
        c = idx % cols

        h, w = img.shape[:2]
        scale = min(cell_w / w, cell_h / h)

        new_w = int(w * scale)
        new_h = int(h * scale)

        resized = cv2.resize(img, (new_w, new_h))

        y = r * cell_h + (cell_h - new_h) // 2
        x = c * cell_w + (cell_w - new_w) // 2

        grid[y:y+new_h, x:x+new_w] = resized

    return grid


def resize_keep_16_9(frame, target_width=320):
    h, w = frame.shape[:2]
    target_height = int(target_width * 9 / 16)

    return cv2.resize(frame, (target_width, target_height))


def extract_frames(cap, total_frames,num_frames,resizeWidth=0):
    step = total_frames / (num_frames + 1)
    frames = []
    for i in range(1, num_frames + 1):
        frame_id = int(i * step)

        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_id)
        ret, frame = cap.read()

        if ret:
            if resizeWidth:
              frame = resize_keep_16_9(frame,resizeWidth)
            frames.append(frame)
    
    return frames


def getThumbnail(cap,videoPath):
  videoSplited = videoPath.split(".")
  videoSplited.pop()
  videoName = "".join(videoSplited)

  videoThumbnail = f"{videoName}-thumbnail.png"

  if not os.path.exists(videoThumbnail): 
    total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    videoWidth = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    videoHeight = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frames = extract_frames(cap,total_frames,16)
    grid = create_grid_from_video(frames,4,4,videoWidth,videoHeight)
    cv2.imwrite(videoThumbnail,grid)


def getMiniature(cap,videoPath):
  videoSplited = videoPath.split(".")
  videoSplited.pop()
  videoName = "".join(videoSplited)
      
  videoMiniature = f"{videoName}-miniature.png"

  if not os.path.exists(videoMiniature):
    total_frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    miniature =  extract_frames(cap,total_frames,1,resizeWidth=640)[0]
    cv2.imwrite(videoMiniature,miniature) 
    

def getThumbnailsAndMiniatures(masterPath:Path):

  if not masterPath.is_dir():
    raise NotADirectoryError(masterPath)

  folders: list[str] = os.listdir(masterPath)

  for folder in folders:
    folderPath: str = os.path.join(masterPath,folder)
    videos = [video for video in os.listdir(folderPath) if isVideo(video)]

    for video in videos:
      videoPath:str = os.path.join(folderPath,video)
      cap = cv2.VideoCapture(videoPath)
      getMiniature(cap,videoPath)
      getThumbnail(cap,videoPath)


def removeMiniaturesAndThumbnails(path):
  folders = os.listdir(path)
  for folder in folders:
    files = os.listdir(os.path.join(path,folder))

    imgRegex = re.compile(r"\.(jpg|jpeg|webp|png|gif)$")
    thumbPath = re.compile(r"^thumbnail\.(jpg|jpeg|webp|png|gif)$")

    imgs = [file for file in files if imgRegex.search(file)!=None]
    thumbnail = [img for img in imgs if thumbPath.search(img)!=None][0]
    imgs.remove(thumbnail)
    
    for img in imgs:
      imgPath = os.path.join(path,folder,img)
      if os.path.exists(imgPath):
        os.unlink(imgPath)


if __name__ == "__main__":
  load_dotenv()
  masterFolder = Path(os.getenv("staticFolder",""))
  hentais = Path(os.getenv("hentaisFolder",""))

  if not Path.is_dir(masterFolder):
     raise NotADirectoryError(masterFolder)
  
  path = Path(os.path.join(masterFolder,hentais))

  if not Path.is_dir(path):
     raise NotADirectoryError(path)
  