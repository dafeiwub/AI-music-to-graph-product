# AI音乐图谱生成器 - 安装指南

## 环境要求

- Python 3.8+
- Node.js 16+
- npm 或 yarn

## 后端安装

1. **创建虚拟环境**
   ```bash
   cd backend
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **安装Python依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **安装librosa和Basic Pitch（首次使用）**
   ```bash
   pip install librosa basic-pitch soundfile
   ```

## 前端安装

1. **进入前端目录**
   ```bash
   cd frontend
   ```

2. **安装依赖**
   ```bash
   npm install
   ```

## 运行项目

### 方法1：使用脚本启动（推荐）

#### Windows:
```bash
cd backend
start.bat
```

#### Linux/Mac:
```bash
cd backend
chmod +x start.sh
./start.sh
```

### 方法2：手动启动

#### 启动后端服务
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

#### 启动前端服务
```bash
cd frontend
npm start
```

## 访问应用

打开浏览器访问：http://localhost:3000

## 注意事项

1. **Basic Pitch模型**：首次运行时会自动下载模型（约100MB）
2. **音频文件**：支持MP3和WAV格式，最大10MB
3. **处理时间**：音频处理可能需要几秒到几分钟，取决于音频长度和复杂度

## 常见问题

1. **模块导入错误**：确保所有Python依赖都已正确安装
2. **端口占用**：如果8000或3000端口被占用，请使用其他端口
3. **音频处理失败**：检查音频文件格式是否正确，或尝试使用其他音频文件