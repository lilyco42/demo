# Steam用户信息爬虫

这是一个用于爬取Steam社区用户信息的Python爬虫工具。它可以提取用户的详细信息，包括基本信息、统计数据、最近活动、徽章和游戏信息。

## 功能特性

### 基础功能
- 提取用户基本信息（用户名、Steam ID、等级、地理位置、加入日期、个人简介）
- 提取用户统计数据（徽章数量、游戏数量、最近两周游戏时间）
- 提取最近活动（最近游玩的游戏、游戏时间、成就进度）
- 提取徽章信息（徽章名称、描述、图标）
- 提取游戏信息（最近游戏数量、总游戏数量）
- 将结果保存为结构化的JSON文件
- 支持命令行参数指定URL

### 新增功能
- **在线状态显示**：提取用户的在线状态（Currently Online/Currently Offline/In Game等）
- **定时任务**：支持定时自动爬取，可配置爬取间隔
- **多时间存储**：按时间组织存储数据，保留历史记录
- **历史分析**：查看用户的爬取历史和在线状态变化
- **Web API接口**：提供REST API访问爬取数据（FastAPI）

## 安装依赖

```bash
cd demo
uv add beautifulsoup4 requests schedule fastapi uvicorn
```

或使用pip：
```bash
pip install beautifulsoup4 requests schedule fastapi uvicorn
```

## 使用方法

### 1. 单次爬取（基础功能）
```bash
# 使用默认URL
python crawl_user.py

# 指定用户URL
python crawl_user.py https://steamcommunity.com/profiles/76561199079403495

# 使用自定义ID
python crawl_user.py https://steamcommunity.com/id/用户名
```

### 2. 定时爬取（新增功能）
```bash
# 每60分钟爬取一次（默认）
python scheduled_crawler.py https://steamcommunity.com/profiles/76561199079403495

# 每30分钟爬取一次
python scheduled_crawler.py --interval 30 https://steamcommunity.com/profiles/76561199079403495

# 每30分钟爬取一次，使用自定义标签
python scheduled_crawler.py --interval 30 --tag "monitoring" https://steamcommunity.com/profiles/76561199079403495

# 只执行一次，不安排定时任务
python scheduled_crawler.py --once https://steamcommunity.com/profiles/76561199079403495
```

### 3. 查看历史记录（新增功能）
```bash
# 列出所有爬取过的用户
python history_tool.py --list

# 查看指定用户的详细信息
python history_tool.py --user "和泉妃爱我的菜"

# 查看用户的在线状态历史
python history_tool.py --user "和泉妃爱我的菜" --status
```

### 4. Web API接口（新增功能）
```bash
# 启动FastAPI服务器
python web_api.py

# 在另一个终端中测试API
python test_api.py
```

### 5. 直接使用爬虫类
```python
from user_info_crawler import SteamUserCrawler

crawler = SteamUserCrawler()
user_info = crawler.crawl_user('https://steamcommunity.com/profiles/76561199079403495')

if user_info:
    # 打印摘要信息（包含在线状态）
    crawler.print_summary(user_info)
    
    # 保存到JSON文件
    crawler.save_to_json(user_info, 'user_info.json')
```

## Web API接口

### 启动服务器
```bash
python web_api.py
```
服务器将在 http://localhost:8000 启动

### API端点

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | `/` | API首页（HTML界面） |
| GET | `/api/health` | 健康检查 |
| GET | `/api/users` | 获取所有用户列表 |
| GET | `/api/user/{username}` | 获取指定用户的最新信息 |
| GET | `/api/user/{username}/history` | 获取用户爬取历史 |
| GET | `/api/user/{username}/status-history` | 获取用户在线状态历史 |
| POST | `/api/crawl` | 爬取指定URL的用户信息 |
| GET | `/api/crawl/latest` | 获取最新爬取记录 |

### API文档
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 使用示例
```bash
# 获取所有用户
curl http://localhost:8000/api/users

# 获取用户信息
curl http://localhost:8000/api/user/和泉妃爱我的菜

# 爬取新用户
curl -X POST "http://localhost:8000/api/crawl?url=https://steamcommunity.com/profiles/76561199079403495"
```

## 输出示例

### 控制台输出（包含在线状态）
```
============================================================
Steam用户信息摘要 - 2025-12-18 23:54:17
============================================================
用户名: 和泉妃爱我的菜
Steam ID: 76561199079403495
等级: 6
在线状态: Currently Offline
所在地: China
加入时间: August 3, 2020
个人简介: 我是神经病...
徽章数量: 5
游戏数量: 43
最近两周游戏时间: 13.8 hours past 2 weeks

最近活动 (3个游戏):
  1. Counter-Strike 2
     总游戏时间: 527 hrs on record
     最后游玩: last played on Dec 17
  2. The Forest
     总游戏时间: 4.2 hrs on record
     最后游玩: last played on Dec 15
  3. The Binding of Isaac: Rebirth
     总游戏时间: 1.9 hrs on record
     最后游玩: last played on Dec 14
```

### JSON输出结构
```json
{
  "basic_info": {
    "username": "和泉妃爱我的菜",
    "steam_id": "76561199079403495",
    "summary": "我是神经病",
    "level": "6",
    "location": "China",
    "member_since": "August 3, 2020",
    "status": "Currently Offline"
  },
  "stats": {
    "badges_count": "5",
    "games_count": "43",
    "recent_playtime": "13.8 hours past 2 weeks"
  },
  "recent_activity": [...],
  "badges": [...],
  "games": {...},
  "crawl_metadata": {
    "timestamp": "2025-12-18T23:54:17.852428",
    "url": "https://steamcommunity.com/profiles/76561199079403495",
    "tag": "scheduled"
  }
}
```

## 项目结构

```
demo/
├── main.py                    # 原始示例代码（简单爬取HTML）
├── user_info_crawler.py       # 主爬虫类（包含在线状态提取）
├── crawl_user.py              # 命令行接口（单次爬取）
├── scheduled_crawler.py       # 定时爬虫（支持定时任务和多时间存储）
├── history_tool.py            # 历史记录分析工具
├── web_api.py                 # FastAPI Web接口（新增）
├── test_api.py                # API测试脚本（新增）
├── debug_parser.py            # 调试工具
├── README_CN.md               # 说明文档
├── pyproject.toml             # 项目依赖配置
├── steam_user_和泉妃爱我的菜.json  # 示例输出
├── sogou.html                 # 原始HTML页面（示例）
└── user_data/                 # 多时间存储目录（自动生成）
    ├── crawl_history.json     # 爬取历史记录
    └── 和泉妃爱我的菜/         # 用户数据目录
        └── *.json             # 按时间存储的用户数据文件
```

## 技术细节

### 使用的库
- `requests`: 发送HTTP请求获取页面内容
- `beautifulsoup4`: 解析HTML并提取数据
- `schedule`: 定时任务调度
- `fastapi`: Web API框架
- `uvicorn`: ASGI服务器
- `re`: 正则表达式匹配
- `json`: 数据序列化

### 数据提取策略
1. **HTML解析**: 使用BeautifulSoup解析Steam社区页面
2. **CSS选择器**: 通过类名和标签名定位元素
3. **正则表达式**: 提取特定格式的数据（如日期、ID）
4. **错误处理**: 多种选择器备选方案，提高健壮性
5. **时间戳管理**: 自动添加爬取时间戳和元数据

### 多时间存储机制
1. **按用户组织**: 每个用户有独立的目录
2. **时间戳文件名**: 文件名包含日期和时间，便于排序和查找
3. **历史记录索引**: 维护全局的爬取历史记录文件
4. **状态跟踪**: 记录每次爬取时的用户在线状态

### 支持的用户URL格式
- `https://steamcommunity.com/profiles/76561199079403495` (数字ID)
- `https://steamcommunity.com/id/用户名` (自定义ID)

## 注意事项

1. **遵守Robots协议**: 请尊重Steam的robots.txt，不要过度频繁请求
2. **用户隐私**: 仅爬取公开信息，尊重用户隐私设置
3. **网络限制**: 可能需要处理网络错误和超时
4. **页面变更**: Steam页面结构可能变化，需要定期更新选择器
5. **定时任务**: 合理安排爬取间隔，避免对目标服务器造成压力
6. **API安全**: 生产环境需要添加认证和限流

## 扩展功能建议

1. **代理支持**: 添加代理服务器支持
2. **批量爬取**: 支持同时监控多个用户
3. **数据库存储**: 使用数据库替代文件存储
4. **Web界面**: 创建Web界面查看监控结果
5. **通知功能**: 当用户状态变化时发送通知
6. **数据分析**: 对历史数据进行统计分析
7. **API认证**: 添加JWT认证保护API

## 许可证

本项目仅供学习和研究使用。请遵守相关法律法规和网站的使用条款。

## 更新日志

### v1.0 (基础版本)
- 基础爬虫功能
- 提取用户基本信息、统计数据、最近活动、徽章、游戏信息

### v1.1 (新增功能)
- 添加在线状态显示
- 添加定时任务功能
- 添加多时间存储
- 添加历史记录分析工具
- 改进错误处理和选择器健壮性

### v1.2 (新增功能)
- 添加FastAPI Web接口
- 提供REST API访问爬取数据
- 添加API测试脚本
- 完善项目文档
