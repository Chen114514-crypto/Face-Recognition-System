# 构建阶段
FROM node:18-alpine as builder

WORKDIR /app

COPY package.json .
RUN npm install --registry https://registry.npmmirror.com

COPY . .
RUN npm run build

# 生产阶段
FROM nginx:alpine

# 复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html

# Nginx 配置（支持 Vue Router history 模式，代理 API）
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
