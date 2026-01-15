import math


class Tracker:
    def __init__(self, max_disappeared=20):
        # Store the center positions of the objects
        # Dictionary format: {id: (center_x, center_y)}
        self.center_points = {}

        # Store how many frames an ID has been missing
        self.disappeared = {}

        # How many frames to wait before deleting an object
        self.max_disappeared = max_disappeared

        self.id_count = 0

    def update(self, detections):
        # List of objects to return: (x, y, w, h, id)
        objects_bbs_ids = []

        # 1. Get center points of NEW detections
        input_centroids = []
        for det in detections:
            x, y, w, h = det["bbox"]
            cx = (x + x + w) // 2
            cy = (y + y + h) // 2
            input_centroids.append((cx, cy, det["bbox"], det["label"]))

        # 2. If we are tracking no objects, register all new detections
        if len(self.center_points) == 0:
            for i in range(len(input_centroids)):
                self.register(input_centroids[i])

        # 3. If we are already tracking objects, try to match them
        else:
            object_ids = list(self.center_points.keys())
            object_centroids = list(self.center_points.values())

            # Keep track of which current object IDs we have matched
            # and which input detections we have used
            used_object_ids = set()
            used_input_indices = set()

            # Iterate over every existing object and try to find a match
            for idx, obj_id in enumerate(object_ids):
                object_center = object_centroids[idx]

                best_dist = 99999
                best_input_idx = -1

                # Find the closest new detection to this existing object
                for i, input_c in enumerate(input_centroids):
                    if i in used_input_indices:
                        continue  # Already matched

                    dist = math.hypot(object_center[0] - input_c[0], object_center[1] - input_c[1])

                    if dist < best_dist:
                        best_dist = dist
                        best_input_idx = i

                # MATCH THRESHOLD: 50 pixels
                if best_dist < 50 and best_input_idx != -1:
                    # We found a match! Update the object.
                    input_data = input_centroids[best_input_idx]  # (cx, cy, bbox, label)

                    self.center_points[obj_id] = (input_data[0], input_data[1])
                    self.disappeared[obj_id] = 0  # Reset disappeared count

                    # Add to results
                    objects_bbs_ids.append({
                        "id": obj_id,
                        "bbox": input_data[2],
                        "label": input_data[3]
                    })

                    used_object_ids.add(obj_id)
                    used_input_indices.add(best_input_idx)

            # 4. Handle LOST objects (Existing IDs that were NOT matched)
            for obj_id in object_ids:
                if obj_id not in used_object_ids:
                    self.disappeared[obj_id] += 1

                    # Only delete if it has been missing for too long
                    if self.disappeared[obj_id] > self.max_disappeared:
                        self.deregister(obj_id)
                    else:
                        # Optional: Return the object even if not seen this frame (prediction)
                        # For counting, usually we DON'T return it to avoid ghost boxes,
                        # but we keep it in memory so the ID isn't reset.
                        pass

            # 5. Handle NEW objects (Input detections that were NOT matched)
            for i in range(len(input_centroids)):
                if i not in used_input_indices:
                    self.register(input_centroids[i])
                    # Add the new object to the result list immediately
                    # We need the ID we just created, which is self.id_count - 1
                    new_id = self.id_count - 1
                    input_data = input_centroids[i]
                    objects_bbs_ids.append({
                        "id": new_id,
                        "bbox": input_data[2],
                        "label": input_data[3]
                    })

        return objects_bbs_ids

    def register(self, input_centroid):
        # input_centroid is (cx, cy, bbox, label)
        self.center_points[self.id_count] = (input_centroid[0], input_centroid[1])
        self.disappeared[self.id_count] = 0
        self.id_count += 1

    def deregister(self, object_id):
        del self.center_points[object_id]
        del self.disappeared[object_id]