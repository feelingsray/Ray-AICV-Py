# 构建方式
```bash

docker rm -f jy-aiot-ocr 2>/dev/null || true
docker build --no-cache --platform linux/amd64 -t feelingswl/jy-aiot-ocr:v1.0.0 .
docker run -d --name jy-aiot-ocr --platform linux/amd64 -p 12900:12900 feelingswl/jy-aiot-ocr:v1.0.0
docker logs -f jy-aiot-ocr
```

# 发布到docker hub
```bash

docker push feelingswl/jy-aiot-ocr:v1.0.0

```