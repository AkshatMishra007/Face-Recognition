import cv2
import face_recognition
import pickle
import os

folderPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resources", "images")
imagePaths = os.listdir(folderPath)

imgList = []
studentIds = []

for filename in imagePaths:
    fullPath = os.path.join(folderPath, filename)
    img = cv2.imread(fullPath)

    if img is None:
        continue

    imgList.append(img)
    studentIds.append(os.path.splitext(filename)[0])

print(studentIds)

def generateEncodings(images):
    encodingList = []
    for idx, img in enumerate(images):
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encodes = face_recognition.face_encodings(img)

        if len(encodes) > 0:
            encodingList.append(encodes[0])
    return encodingList

print("ENCODING STARTED")
knownEncodings = generateEncodings(imgList)
encodeData = [knownEncodings, studentIds]

file = open("EncodeFile.p", 'wb')
pickle.dump(encodeData, file)
file.close()

print("ENCODING COMPLETE")
print("FILE SAVED")
