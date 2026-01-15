import cv2

class Camera:
    def __init__(self, source=0):
        # Initialize the video capture
        self.cap = cv2.VideoCapture(source)
        if not self.cap.isOpened():
            print(f"⚠️ Warning: Camera source {source} could not be opened.")

    def get_frame(self):
        # Read a new frame
        ret, frame = self.cap.read()
        if not ret:
            return None
        return frame

    def release(self):
        # Release the resource
        self.cap.release()