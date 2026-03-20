FROM python:3.10-slim

# 运行时依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 先安装 PyTorch CPU（从官方 wheel 仓库，无需编译）
RUN pip install --no-cache-dir \
    torch==2.1.0+cpu \
    torchvision==0.16.0+cpu \
    --index-url https://download.pytorch.org/whl/cpu

# 其余依赖从阿里云镜像安装
COPY requirements.txt .
RUN pip install --no-cache-dir \
    -i https://mirrors.aliyun.com/pypi/simple/ \
    --extra-index-url https://pypi.org/simple \
    -r requirements.txt

# 预下载 MTCNN + InceptionResnetV1(vggface2) 权重，缓存进镜像
RUN python -c "\
from facenet_pytorch import MTCNN, InceptionResnetV1; \
MTCNN(); \
InceptionResnetV1(pretrained='vggface2').eval(); \
print('人脸模型预加载完成') \
"

COPY app/ .

RUN mkdir -p /app/face_photos

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
