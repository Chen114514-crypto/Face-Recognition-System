# 人脸识别签到系统 - 快速启动

## 环境要求
- Docker Desktop（已安装）
- 摄像头设备

## 一键启动

```bash
# Windows PowerShell 或 CMD
cd face-attendance-system
docker compose up --build -d
```

> ⚠️ **首次启动**需要编译 dlib 库（约 10~20 分钟），后续启动只需 30 秒。

## 访问地址

| 服务 | 地址 |
|------|------|
| 前端界面 | http://localhost |
| 后端 API | http://localhost:8000 |
| API 文档 | http://localhost:8000/docs |

默认管理员账号：`admin` / `admin123`

## 使用流程

### 1. 注册用户和人脸
1. 进入「用户管理」页面
2. 点击「新增用户」，填写学号、姓名等信息
3. 点击用户行的「注册人脸」按钮
4. 开启摄像头拍照，或上传照片
5. 点击「注册人脸」完成

### 2. 人脸签到
1. 进入「人脸签到」页面
2. 选择课程（可选）
3. 点击「开启摄像头」
4. 站在摄像头前，系统每 2 秒自动识别一次
5. 识别成功后自动记录签到

### 3. 查看记录
- 「签到记录」页面：查看/筛选所有签到记录，支持导出 CSV
- 「数据统计」页面：查看近 7 天趋势图和注册情况

## 常用命令

```bash
# 查看运行状态
docker compose ps

# 查看后端日志
docker compose logs -f backend

# 停止服务
docker compose down

# 重启后端（修改代码后）
docker compose restart backend

# 完全重建
docker compose down -v && docker compose up --build -d
```

## 系统架构

```
[浏览器摄像头] → [Vue3前端:80] → [Nginx反向代理]
                                       ↓
[人脸特征库] ← [FastAPI后端:8000] ← [/api/*]
     ↕                ↕
  [MySQL:3306]    [Redis:6379]
```

## 多核优化说明

后端使用 `ProcessPoolExecutor` 实现任务分解：
- 主进程：处理 HTTP 请求/响应
- 工作进程（最多4个）：并行执行人脸识别（CPU密集型）
- 通过 asyncio 协调异步 I/O 和 CPU 计算

适合 ARM 多核平台（如华为鲲鹏、树莓派等），可通过环境变量 `WORKERS=8` 调整进程数。

## 对接华为云

后续对接华为云时，修改 `docker-compose.yml` 中的环境变量：
```yaml
DATABASE_URL: mysql+pymysql://user:pass@华为云RDS地址:3306/attendance_db
```
其他服务保持不变，实现平滑迁移。
