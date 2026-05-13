# -*- coding:utf-8 -*-

from ultralytics import YOLO

# 标注工具:CVAT  Label Studio
def main():
    print("")

    modelV8 = YOLO("models/yolov8n.pt")
    print("Model loaded:", modelV8.info())

    modelV11 = YOLO("models/yolo11n.pt")
    print("Model loaded", modelV11.info())

    model = modelV11

    model.train()


if __name__ == "__main__":
    main()
