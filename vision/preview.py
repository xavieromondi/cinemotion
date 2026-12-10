import argparse
import cv2
from vision.framing import framing_error

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--camera",type=int,default=0)
    args=parser.parse_args()
    detector=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
    if detector.empty():
        raise RuntimeError("Face detector unavailable")
    cap=cv2.VideoCapture(args.camera)
    try:
        if not cap.isOpened():
            raise RuntimeError("Cannot open webcam")
        while True:
            ok,frame=cap.read()
            if not ok:
                break
            h,w=frame.shape[:2]
            gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
            faces=detector.detectMultiScale(gray,scaleFactor=1.1,minNeighbors=5,minSize=(40,40))
            status="No target"
            if len(faces):
                box=tuple(map(int,max(faces,key=lambda b:b[2]*b[3])))
                x,y,bw,bh=box
                ex,ey=framing_error(box,w,h)
                cv2.rectangle(frame,(x,y),(x+bw,y+bh),(0,220,0),2)
                cv2.line(frame,(w//2,h//2),(x+bw//2,y+bh//2),(0,220,0),2)
                status=f"Framing error: x={ex:+.2f} y={ey:+.2f}"
            cv2.drawMarker(frame,(w//2,h//2),(255,255,255),cv2.MARKER_CROSS,20,2)
            cv2.putText(frame,status,(10,30),cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)
            cv2.imshow("CineMotion Vision - preview only",frame)
            if cv2.waitKey(1)&0xff == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

if __name__=="__main__":
    main()
