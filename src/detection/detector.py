import cv2


class Detector:
    def __init__(self):
        # ====================================================================
        #  USER SETTINGS: CONTROL PANEL
        # ====================================================================

        # 1. TRAINING MODE
        #    True  = Shows "A:4500 R:1.2" (Use this to gather data)
        #    False = Shows "Person", "Chair" (Use this for the final app)
        self.TRAINING_MODE = False

        # 2. MOTION SENSITIVITY
        #    Lower varThreshold (e.g., 25) = Detects small movements
        #    Higher varThreshold (e.g., 100) = Ignores wind/lighting changes
        self.backSub = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=50, detectShadows=False)

        print(f"🚀 Detector initialized. Training Mode: {self.TRAINING_MODE}")

    def detect(self, frame):
        """
        Detects moving objects and classifies them based on shape and size.
        """
        # 1. Apply Background Subtraction (Get the moving pixels)
        fg_mask = self.backSub.apply(frame)

        # 2. Clean up noise (Morphological Operations)
        #    Removes white dots (noise) and fills in black gaps (holes in objects)
        _, fg_mask = cv2.threshold(fg_mask, 240, 255, cv2.THRESH_BINARY)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel)

        # 3. Find Contours (The outline of the shapes)
        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        detections = []

        for cnt in contours:
            area = cv2.contourArea(cnt)

            # FILTER: Ignore very small noise (e.g., bugs, dust)
            # You might need to change this if your objects are tiny!
            if area < 500:
                continue

            # Get the bounding box
            x, y, w, h = cv2.boundingRect(cnt)

            # Calculate Aspect Ratio (Height divided by Width)
            # > 1.0 means TALL (like a person standing)
            # < 1.0 means WIDE (like a car or animal)
            aspect_ratio = float(h) / float(w)

            # ================================================================
            #  LOGIC: DETERMINE THE LABEL
            # ================================================================
            label = "Unknown"

            if self.TRAINING_MODE:
                # --- TRAINING MODE ---
                # Show the stats on screen so you can write them down.
                # A = Area (Size), R = Ratio (Shape)
                label = f"A:{int(area)} R:{aspect_ratio:.2f}"

            else:
                # --- PRODUCTION MODE (Classify based on your rules) ---
                # YOU MUST EDIT THESE NUMBERS AFTER "TRAINING"

                # Rule 1: PERSON (Tall and reasonably big)
                if area > 3000 and aspect_ratio > 1.6:
                    label = "Person"

                # Rule 2: ANIMAL / CAR (Wide and big)
                elif area > 2000 and aspect_ratio < 1.0:
                    label = "Animal/Car"

                # Rule 3: CHAIR / BOX (Medium size, square-ish)
                elif (1000 < area < 3000) and (0.8 < aspect_ratio < 1.4):
                    label = "Chair/Box"

                # Rule 4: SMALL ITEMS
                elif area < 1000:
                    label = "Small Item"

            # Add to the list of detections
            detections.append({
                "bbox": (x, y, w, h),
                "label": label,
                "confidence": 1.0  # Motion detection is always "sure" it sees motion
            })

        return detections