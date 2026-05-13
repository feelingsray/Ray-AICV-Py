# -*- coding:utf-8 -*-
import cv2
from ultralytics import YOLO

def main():
    print("")

    modelV8 = YOLO("models/yolov8n.pt")
    print("Model loaded:",modelV8.info())

    modelV11 = YOLO("models/yolo11n.pt")
    print("Model loaded",modelV11.info())

    model = modelV11

    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Can't receive frame")
            break

        # 使用YOLO模型进行识别
        results = model.predict(
            source=frame,
            #stream=True,
            conf=0.8,          # 置信度过滤
            iou=0.5,
            verbose=False
        )
        # 分析识别结果
        for result in results:
            for box in result.boxes:
               if box is not None:
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    conf = float(box.conf)
                    cls_id = int(box.cls)
                    label = f"{result.names[cls_id]}:{conf:.2f},{x1:.2f},{y1:.2f},{x2:.2f},{y2:.2f}"
                    print(label)
                    # cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    # cv2.putText(
                    #     frame, label,
                    #     (x1, y1 +10),
                    #     cv2.FONT_HERSHEY_SIMPLEX,
                    #     0.5, (0, 255, 0), 2
                    # )


        #return
        # 将结果绘制在帧上
        annotated_frame = results[0].plot()  # 获取带有标注的帧
        # 显示结果帧
        cv2.imshow('YOLO Camera Output', annotated_frame)
        #cv2.imshow("Frame", frame)
        # 按 'q' 键退出循环
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
