# 人脸识别考勤管理系统 (Face Recognition Attendance System)

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Vue](https://img.shields.io/badge/vue-3.x-green.svg)
![Docker](https://img.shields.io/badge/docker-ready-blue.svg)

## 📝 项目简介
本项目是一款基于深度学习人脸识别技术的企业级考勤管理系统。系统采用前后端分离架构，通过 Web 摄像头实现非接触式自动签到，并具备完善的后台管理功能。

**核心亮点：**
- **高精度识别**：基于 MTCNN 探测与 InceptionResnetV1 (FaceNet) 特征提取算法。
- **暗黑科技风**：采用现代化的暗色调 UI 设计，支持毛玻璃特效与响应式布局。
- **全流程管控**：涵盖学生管理、排课系统、实时签到及统计报表。
- **容器化部署**：支持 Docker 一键部署，环境零冲突。

---

## 🛠 技术栈
- **后端**：Python (FastAPI), SQLAlchemy (ORM), Redis (缓存), MySQL 8.0 (持久化)
- **前端**：Vue 3 (Composition API), Vite, Element Plus, Axios
- **AI/ML**：PyTorch, MTCNN, FaceNet (facenet-pytorch)
- **运维**：Docker, Docker Compose, Nginx

---

## 🚀 快速启动 (Docker 部署)

### 1. 克隆项目
```bash
git clone https://github.com/Chen114514-crypto/Face-Recognition-System.git
cd Face-Recognition-System
```

### 2. 启动服务
```bash
docker-compose up --build -d
```

### 3. 访问系统
- **前端地址**：`http://localhost` (或你的域名)
- **默认账号**：`admin`
- **默认密码**：`admin123`

---

## 📖 使用指南

### 1. 基础配置
- **学生录入**：在 `用户管理` 中添加学生，并点击“注册人脸”上传正面清晰照片。
- **课程创建**：在 `课程管理` 中创建教学科目。

### 2. 编排课表 (关键步骤)
**注意**：为了确保安全性与系统性能，摄像头仅在“有课时段”才会激活。
- 进入 `课表管理`。
- 在对应的星期和节次点击，绑定课程。
- 确保当前时间处于排课时间范围内。

### 3. 开启签到
- 进入 `人脸签到` 页面。
- 浏览器请求摄像头权限时点击“允许”。
- 系统自动抓取人脸并比对，判定出勤状态（正常/迟到）。

---

## 🖼 界面预览
*(建议在此处上传截图到 GitHub 后补充链接)*
- [x] 居中暗色调登录页
- [x] 响应式管理后台
- [x] 实时视频识别窗口

---

## 🤝 贡献与反馈
如果你在使用过程中遇到任何问题，欢迎提交 Issue 或 Pull Request。

**Author**: Chen114514
