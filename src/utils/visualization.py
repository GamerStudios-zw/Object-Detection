import cv2


def draw_results(frame, tracked_objects, counts):
    """
    Draws bounding boxes, IDs, and the count summary on the frame.
    """
    # 1. Draw Objects
    for obj in tracked_objects:
        # Unpack the tuple (x, y, width, height)
        x, y, w, h = obj["bbox"]
        label = obj["label"]
        obj_id = obj["id"]

        # Color setup (Green for box)
        color = (0, 255, 0)

        # Draw Bounding Box
        cv2.rectangle(frame, (int(x), int(y)), (int(x + w), int(y + h)), color, 2)

        # Draw Label Background
        text = f"ID: {obj_id} | {label}"
        (text_w, text_h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        cv2.rectangle(frame, (int(x), int(y - 20)), (int(x + text_w), int(y)), color, -1)

        # Draw Text
        cv2.putText(frame, text, (int(x), int(y - 5)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)

    # 2. Draw Count Summary (Top-Left Corner)
    # Background for counts
    cv2.rectangle(frame, (0, 0), (200, 30 + (len(counts) * 30)), (0, 0, 0), -1)

    cv2.putText(frame, "COUNTS:", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    y_offset = 60
    for label, count in counts.items():
        count_text = f"{label.capitalize()}: {count}"
        cv2.putText(frame, count_text, (10, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        y_offset += 30