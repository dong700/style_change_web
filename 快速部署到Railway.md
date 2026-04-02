# 🎯 3分钟快速部署到 Railway

## 准备工作（首次需要）

### 1. 上传代码到 GitHub

**如果你已有 GitHub 仓库，跳过此步**

#### 方法 A：创建新仓库
```bash
# 在项目目录执行
git init
git add .
git commit -m "初始化项目"
git branch -M main
git remote add origin https://github.com/你的用户名/仓库名.git
git push -u origin main
```

#### 方法 B：网页上传
1. GitHub 创建新仓库
2. 点击 "uploading an existing file"
3. 拖拽所有文件上传
4. 点击 "Commit changes"

---

## 开始部署（3步完成）

### 第 1 步：访问 Railway
```
打开：https://railway.app
点击：Start with GitHub
授权：允许 Railway 访问你的 GitHub
```

### 第 2 步：创建项目
```
点击：New Project
选择：Deploy from GitHub repo
选择：你的项目仓库
点击：Deploy Now
```

### 第 3 步：等待完成
```
等待 2-3 分钟
看到 ✓ SUCCESS 表示部署成功
```

---

## 获取访问地址

### 方式 1：自动域名
```
Railway 会自动生成域名：
https://你的项目名.up.railway.app
```

### 方式 2：自定义域名
```
1. 进入项目页面
2. 点击 Settings → Domains
3. 点击 "Generate Domain"
4. 获得域名：https://xxx.up.railway.app
```

---

## 测试服务

### 1. 健康检查
```bash
curl https://你的域名/api/health
# 返回：{"status":"ok"}
```

### 2. 访问前端
```
浏览器打开：https://你的域名
```

### 3. API 文档
```
浏览器打开：https://你的域名/docs
```

---

## 完成！🎉

现在你的系统已经部署到云端，可以：
- ✅ 通过公网 URL 访问
- ✅ 分享给其他人使用
- ✅ 24 小时在线服务

---

## 📊 免费额度说明

Railway 提供每月 $5 的免费额度：
- ✅ 足够个人使用
- ✅ 无需绑定信用卡（首次）
- ✅ 超出后才会收费

---

## 🔧 可选配置

### 添加环境变量（如果需要 API 密钥）
```
1. 进入项目页面
2. 点击 Variables 标签
3. 添加：
   Name: COZE_WORKLOAD_IDENTITY_API_KEY
   Value: 你的API密钥
4. 点击 Add
5. 服务会自动重启
```

### 查看日志
```
1. 进入项目页面
2. 点击 Deployments
3. 点击最新的部署
4. 查看 Logs 标签
```

---

## ⚠️ 如果遇到问题

### 问题 1：部署失败
**解决**：
```
1. 查看 Logs 找到错误原因
2. 确认 requirements.txt 完整
3. 确认 Python 版本 >= 3.10
```

### 问题 2：无法访问
**解决**：
```
1. 等待 2-3 分钟让服务完全启动
2. 检查域名是否正确
3. 尝试重新部署
```

### 问题 3：服务无响应
**解决**：
```
1. 检查环境变量是否设置
2. 查看 Error Logs
3. 确认端口配置正确
```

---

## 📞 需要帮助？

- Railway 文档：https://docs.railway.app
- Railway Discord：https://railway.app/discord
- 项目文档：`云平台部署指南.md`

---

## 🎁 下一步

部署成功后：
1. ✅ 测试所有功能
2. ✅ 添加自定义域名（可选）
3. ✅ 设置环境变量（如需）
4. ✅ 分享给团队使用

---

**就是这么简单！开始部署吧！** 🚀
