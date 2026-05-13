# -*- coding:utf-8 -*-
import os

# Apply runtime flags before importing Paddle-related packages.
# This avoids known CPU runtime issues in some Docker environments
# (onednn/pir compatibility path).
os.environ.setdefault("PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK", "True")
os.environ.setdefault("PADDLE_PDX_MODEL_SOURCE", "modelscope")
os.environ.setdefault("FLAGS_use_mkldnn", "0")
os.environ.setdefault("FLAGS_enable_cinn", "0")
os.environ.setdefault("FLAGS_enable_pir_api", "0")
os.environ.setdefault("FLAGS_enable_pir_in_executor", "0")

import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from utils.calc import calc
from utils.tools import get_path
from paddleocr import PaddleOCR

ocr = PaddleOCR(
    device="cpu",
    enable_mkldnn=False,
    enable_cinn=False,
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=True,
    text_det_limit_side_len=64,
    text_det_box_thresh=0.3,
    text_det_thresh=0.3,
    text_detection_model_dir=get_path("models", "det"),
    text_recognition_model_dir=get_path("models", "rec"),
    textline_orientation_model_dir=get_path("models", "cls"),
)

app = FastAPI(
    title="JY-AIOT-OCR",
    description="矿山鸿雁OCR识别,基于PaddleOCR",
    version="1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    redirect_slashes=True
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产建议限制域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#router = APIRouter()
#app.include_router(router)


def predict_ocr_or_raise(img):
    try:
        return ocr.predict(img)
    except NotImplementedError as exc:
        msg = str(exc)
        if "ConvertPirAttribute2RuntimeAttribute" in msg:
            raise HTTPException(
                status_code=503,
                detail=(
                    "OCR推理引擎与当前CPU执行后端不兼容（onednn/pir）。"
                    "已建议关闭mkldnn/cinn并重建镜像。"
                ),
            ) from exc
        raise HTTPException(status_code=503, detail=f"OCR推理失败: {msg}") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"OCR推理失败: {exc}") from exc


@app.post("/ocr/")
@app.post("/ocr")
async def ocr_api(request: Request):
    if ocr is None:
        raise HTTPException(status_code=503, detail="OCR 模型未完成初始化")
    form = await request.form()
    ocr_file = form.get("file")
    if ocr_file is None:
        raise HTTPException(status_code=400, detail="未上传文件")
    content = await ocr_file.read()
    # ⭐ bytes → numpy
    np_arr = np.frombuffer(content, np.uint8)
    # ⭐ numpy → 图像
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail="图片解析失败")
    # ⭐ 正确调用
    result = predict_ocr_or_raise(img)
    if not result:
        raise HTTPException(status_code=503, detail="OCR推理失败:无返回值")
    for res in result:
        if hasattr(res, "rec_texts") and res.rec_texts:
            return " ".join(res.rec_texts), None
        if isinstance(res, dict) and res.get("rec_texts"):
            return " ".join(res["rec_texts"])
    raise HTTPException(status_code=503, detail="OCR推理结果为空")

@app.post("/ocr/calc/")
@app.post("/ocr/calc")
async def ocr_calc(request: Request):
    if ocr is None:
        raise HTTPException(status_code=503, detail="OCR 模型未完成初始化")
    form = await request.form()
    ocr_file = form.get("file")
    if ocr_file is None:
        raise HTTPException(status_code=400, detail="未上传文件")
    content = await ocr_file.read()
    # ⭐ bytes → numpy
    np_arr = np.frombuffer(content, np.uint8)
    # ⭐ numpy → 图像
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail="图片解析失败")
    # ⭐ 正确调用
    result = predict_ocr_or_raise(img)
    if not result:
        raise HTTPException(status_code=503, detail="OCR推理失败:无返回值")
    calc_str = None
    for res in result:
        if hasattr(res, "rec_texts") and res.rec_texts:
            calc_str = " ".join(res.rec_texts)
        if isinstance(res, dict) and res.get("rec_texts"):
            calc_str = " ".join(res["rec_texts"])
    if calc_str is not None:
        data,err = calc(calc_str)
        if err is not None:
            raise HTTPException(status_code=503, detail=str(err))
        else:
            return calc_str,data
    else:
        raise HTTPException(status_code=503, detail="OCR推理结果为空")

def main():
    uvicorn.run(app, host="0.0.0.0", port=12900)


if __name__ == "__main__":
    main()
