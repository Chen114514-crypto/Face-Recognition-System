import numpy as np
import cv2
import base64
import os
import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Optional, List, Tuple
logger = logging.getLogger(__name__)
_mtcnn = None
_resnet = None
_thread_pool: Optional[ThreadPoolExecutor] = None
def _load_models():
    global _mtcnn, _resnet
    if _mtcnn is None or _resnet is None:
        import torch
        from facenet_pytorch import MTCNN, InceptionResnetV1
        device = torch.device('cpu')
        _mtcnn = MTCNN(
            keep_all=True,
            device=device,
            min_face_size=40,
            thresholds=[0.6, 0.7, 0.7],
        )
        _resnet = InceptionResnetV1(pretrained='vggface2').eval().to(device)
        logger.info("人脸识别模型加载完成（MTCNN + InceptionResnetV1/VGGFace2）")
    return _mtcnn, _resnet
def get_thread_pool(workers: int = 4) -> ThreadPoolExecutor:
    global _thread_pool
    if _thread_pool is None:
        _thread_pool = ThreadPoolExecutor(max_workers=workers)
        logger.info(f"人脸识别线程池已创建，工作线程数: {workers}")
    return _thread_pool
def decode_base64_image(image_base64: str) -> np.ndarray:
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]
    image_bytes = base64.b64decode(image_base64)
    nparr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("无法解码图片，请检查图片格式")
    return image
def save_face_photo(image_base64: str, filename: str, save_dir: str) -> str:
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]
    image_bytes = base64.b64decode(image_base64)
    os.makedirs(save_dir, exist_ok=True)
    filepath = os.path.join(save_dir, filename)
    with open(filepath, 'wb') as f:
        f.write(image_bytes)
    return filepath
def _bgr_to_pil(image_bgr: np.ndarray):
    from PIL import Image
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    return Image.fromarray(image_rgb)
def extract_face_encoding(image_bgr: np.ndarray) -> Tuple[Optional[List[float]], str]:
    import torch
    mtcnn, resnet = _load_models()
    pil_img = _bgr_to_pil(image_bgr)
    face_tensors = mtcnn(pil_img)  
    if face_tensors is None:
        return None, "未检测到人脸，请确保正面对着摄像头并光线充足"
    if face_tensors.ndim == 3:
        face_tensors = face_tensors.unsqueeze(0)  
    if face_tensors.shape[0] > 1:
        return None, f"检测到 {face_tensors.shape[0]} 张人脸，注册时请确保画面中只有一个人"
    with torch.no_grad():
        embedding = resnet(face_tensors)  
        embedding = torch.nn.functional.normalize(embedding, p=2, dim=1)
    return embedding[0].numpy().tolist(), "人脸特征提取成功"
def _recognize_sync(
    frame_base64: str,
    known_data: List[Tuple[int, str, str, List[float]]],
    threshold: float,
) -> Optional[dict]:
    import torch
    mtcnn, resnet = _load_models()
    image_bgr = decode_base64_image(frame_base64)
    pil_img = _bgr_to_pil(image_bgr)
    face_tensors = mtcnn(pil_img)
    if face_tensors is None:
        return None
    if face_tensors.ndim == 3:
        face_tensors = face_tensors.unsqueeze(0)
    with torch.no_grad():
        embeddings = resnet(face_tensors)           
        embeddings = torch.nn.functional.normalize(embeddings, p=2, dim=1)
    if not known_data:
        return None
    known_embs = torch.tensor([d[3] for d in known_data], dtype=torch.float32)  
    known_embs = torch.nn.functional.normalize(known_embs, p=2, dim=1)
    best_match = None
    best_score = -1.0
    for emb in embeddings:  
        scores = known_embs @ emb  
        max_idx = int(torch.argmax(scores))
        max_score = float(scores[max_idx])
        if max_score >= threshold and max_score > best_score:
            best_score = max_score
            uid, sid, name, _ = known_data[max_idx]
            best_match = {
                "user_id": uid,
                "student_id": sid,
                "name": name,
                "confidence": round(max_score, 4),
            }
    return best_match
async def recognize_face_async(
    frame_base64: str,
    known_data: List[Tuple[int, str, str, List[float]]],
    threshold: float = 0.6,
    workers: int = 4,
) -> Optional[dict]:
    loop = asyncio.get_event_loop()
    pool = get_thread_pool(workers)
    try:
        result = await loop.run_in_executor(
            pool,
            _recognize_sync,
            frame_base64,
            known_data,
            threshold,
        )
        return result
    except Exception as e:
        logger.error(f"人脸识别异常: {e}", exc_info=True)
        return None
