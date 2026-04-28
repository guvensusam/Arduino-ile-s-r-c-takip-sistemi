import cv2
from deepface import DeepFace
import serial
import time

try:
    arduino = serial.Serial('COM7', 9600, timeout=1)
    time.sleep(2)
    print("\nBASARILI: Arduino'ya baglandi!\n")
except Exception as e:
    print(f"\nDIKKAT HATA: Arduino'ya baglanilamadi! Sebep: {e}\n")
    arduino = None

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)

    try:
        results = DeepFace.analyze(small_frame, actions=['emotion'], enforce_detection=True, silent=True)
        res = results[0] if isinstance(results, list) else results
        emotion = res['dominant_emotion']
        
        region = res['region']
        x = region['x'] * 2
        y = region['y'] * 2
        w = region['w'] * 2
        h = region['h'] * 2

        if emotion == 'angry':
            signal = b'A'
            label = "KIZGIN"
            color = (0, 0, 255)
            
        elif emotion == 'sad':
            signal = b'S'
            label = "UZGUN"
            color = (0, 255, 255)
                
        else:
            signal = b'N'
            label = "NORMAL"
            color = (0, 255, 0)

        if arduino:
            arduino.write(signal)

        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

    except:
        if arduino:
            arduino.write(b'U')
        
        cv2.putText(frame, "UYARI: UYKULU / DIKKATSIZ", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    cv2.imshow('Surucu Takip', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
if arduino:
    arduino.close()
