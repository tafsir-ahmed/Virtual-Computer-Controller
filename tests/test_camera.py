
import cv2

# Open the default webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Error: Could not access webcam.")

else:
    print("Webcam connected successfully!")

    while True:
        success, frame = camera.read()

        if not success:
            print("Could not read camera frame.")
            break

        cv2.imshow("Webcam Test - Press Q to quit", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

# Release the webcam
camera.release()
cv2.destroyAllWindows()
