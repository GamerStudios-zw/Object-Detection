import cv2
import time

# --- IMPORTS ---
from camera.camera import Camera
from detection.detector import Detector
from tracking.tracker import Tracker
from counting.counter import Counter
from utils.visualization import draw_results


def main():
    print("🚀 Initializing modules...")

    # 1. Initialize Camera
    # Use source=0 for webcam, or "video.mp4" for a file
    camera = Camera(source=0)

    # 2. Initialize Detector
    # BLOB MODE: No arguments needed here
    detector = Detector()
    print("✅ Detector initialized")

    # 3. Initialize Tracker and Counter
    tracker = Tracker()
    counter = Counter()

    # Wait for camera to warm up
    time.sleep(1.0)

    while True:
        frame = camera.get_frame()
        if frame is None:
            break

        # 1. DETECT (Find blobs based on motion)
        detections = detector.detect(frame)

        # 2. TRACK (Assign IDs)
        tracked_objects = tracker.update(detections)

        # 3. COUNT (Classify and count)
        counts = counter.update(tracked_objects)

        # 4. DRAW
        draw_results(frame, tracked_objects, counts)

        cv2.imshow("Object Counter", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()