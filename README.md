
#### 使用说明
后端使用python + fastapi + uvicorn + sqlalchemy 
前端使用AndroidStudio flutter
####  后端启动流程
1.  在操作时尽量在终端进入虚拟环境  ...\AItest>.venv/Scripts/activate  
2.  进入backend目录下启动后端服务 cd backend\     后端启动命令：
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
3.  启动成功后，访问 http://127.0.0.1:8000/docs 查看接口文档
4.  访问 http://127.0.0.1:8000/static/live2d/player.html 查看live2d模型是否正常



#### 参与贡献

1.  Fork 本仓库
2.  新建 Feat_xxx 分支
3.  提交代码
4.  新建 Pull Request
