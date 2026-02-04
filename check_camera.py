import cv2
print("Probing cameras 0 to 4...")
for i in range(5):
    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
    if cap.isOpened():
        ret, frame = cap.read()
        print(f"Camera {i}: Opened successfully, frame read: {ret}")
        cap.release()
    else:
        print(f"Camera {i}: Could not open")
