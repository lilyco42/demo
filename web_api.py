"""
Steam用户信息爬虫 - FastAPI Web接口
提供REST API访问爬取的用户数据和历史记录
"""
import os
import json
from datetime import datetime
from typing import List, Dict, Any, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from user_info_crawler import SteamUserCrawler
from history_tool import HistoryAnalyzer


# 数据模型
class UserBasicInfo(BaseModel):
    username: Optional[str] = None
    steam_id: Optional[str] = None
    summary: Optional[str] = None
    level: Optional[str] = None
    location: Optional[str] = None
    member_since: Optional[str] = None
    status: Optional[str] = None


class UserStats(BaseModel):
    badges_count: Optional[str] = None
    games_count: Optional[str] = None
    recent_playtime: Optional[str] = None


class RecentActivity(BaseModel):
    name: Optional[str] = None
    total_playtime: Optional[str] = None
    last_played: Optional[str] = None
    achievements: Optional[str] = None


class BadgeInfo(BaseModel):
    icon_url: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None


class UserInfoResponse(BaseModel):
    basic_info: UserBasicInfo
    stats: UserStats
    recent_activity: List[RecentActivity]
    badges: List[BadgeInfo]
    games: Dict[str, Any]
    crawl_metadata: Optional[Dict[str, Any]] = None


class CrawlHistoryItem(BaseModel):
    timestamp: str
    url: str
    username: str
    tag: str
    filepath: str
    status: str


class StatusHistoryItem(BaseModel):
    time: str
    status: str
    tag: str


class UserSummary(BaseModel):
    username: str
    crawl_count: int
    latest_status: str
    latest_time: str


# 创建FastAPI应用
app = FastAPI(
    title="Steam用户信息爬虫API",
    description="提供Steam用户信息爬取和查询的REST API接口",
    version="1.0.0"
)

# 初始化组件
crawler = SteamUserCrawler()
history_analyzer = HistoryAnalyzer()


@app.get("/", response_class=HTMLResponse)
async def root():
    """API首页"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Steam用户信息爬虫API</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            h1 { color: #333; }
            .endpoint { background: #f5f5f5; padding: 15px; margin: 10px 0; border-radius: 5px; }
            .method { display: inline-block; background: #4CAF50; color: white; padding: 3px 8px; border-radius: 3px; margin-right: 10px; }
            .url { color: #0066cc; font-weight: bold; }
            .desc { margin-top: 5px; color: #666; }
        </style>
    </head>
    <body>
        <h1>Steam用户信息爬虫API</h1>
        <p>提供Steam用户信息爬取和查询的REST API接口</p>
        
        <h2>API端点</h2>
        
        <div class="endpoint">
            <span class="method">GET</span>
            <span class="url">/api/users</span>
            <div class="desc">获取所有爬取过的用户列表</div>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span>
            <span class="url">/api/user/{username}</span>
            <div class="desc">获取指定用户的最新信息</div>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span>
            <span class="url">/api/user/{username}/history</span>
            <div class="desc">获取指定用户的所有爬取历史</div>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span>
            <span class="url">/api/user/{username}/status-history</span>
            <div class="desc">获取指定用户的在线状态历史</div>
        </div>
        
        <div class="endpoint">
            <span class="method">POST</span>
            <span class="url">/api/crawl</span>
            <div class="desc">爬取指定URL的用户信息</div>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span>
            <span class="url">/api/crawl/latest</span>
            <div class="desc">获取最新的爬取记录</div>
        </div>
        
        <h2>使用示例</h2>
        <pre>
# 获取所有用户
curl http://localhost:8000/api/users

# 获取用户信息
curl http://localhost:8000/api/user/和泉妃爱我的菜

# 爬取新用户
curl -X POST http://localhost:8000/api/crawl \
  -H "Content-Type: application/json" \
  -d '{"url": "https://steamcommunity.com/profiles/76561199079403495"}'
        </pre>
        
        <p>API文档: <a href="/docs">/docs</a> (Swagger UI)</p>
        <p>备用文档: <a href="/redoc">/redoc</a> (ReDoc)</p>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/api/users", response_model=List[UserSummary])
async def get_all_users():
    """获取所有爬取过的用户列表"""
    users = history_analyzer.list_users()
    result = []
    
    for username in users:
        crawls = history_analyzer.get_user_crawls(username)
        if crawls:
            latest = crawls[0]
            result.append(UserSummary(
                username=username,
                crawl_count=len(crawls),
                latest_status=latest.get('status', 'Unknown'),
                latest_time=latest.get('timestamp', '')[:19]
            ))
    
    return result


@app.get("/api/user/{username}", response_model=UserInfoResponse)
async def get_user_info(username: str):
    """获取指定用户的最新信息"""
    crawls = history_analyzer.get_user_crawls(username)
    if not crawls:
        raise HTTPException(status_code=404, detail=f"用户 '{username}' 未找到")
    
    # 获取最新的爬取文件
    latest_crawl = crawls[0]
    filepath = latest_crawl.get('filepath')
    
    if not filepath or not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail=f"用户数据文件未找到: {filepath}")
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            user_data = json.load(f)
        
        # 转换为响应模型
        return UserInfoResponse(**user_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取用户数据失败: {str(e)}")


@app.get("/api/user/{username}/history", response_model=List[CrawlHistoryItem])
async def get_user_history(username: str, limit: int = Query(10, ge=1, le=100)):
    """获取指定用户的所有爬取历史"""
    crawls = history_analyzer.get_user_crawls(username)
    if not crawls:
        raise HTTPException(status_code=404, detail=f"用户 '{username}' 未找到")
    
    # 限制返回数量
    crawls = crawls[:limit]
    
    # 转换为响应模型
    result = []
    for crawl in crawls:
        result.append(CrawlHistoryItem(**crawl))
    
    return result


@app.get("/api/user/{username}/status-history", response_model=List[StatusHistoryItem])
async def get_user_status_history(username: str, limit: int = Query(20, ge=1, le=100)):
    """获取指定用户的在线状态历史"""
    status_history = history_analyzer.get_status_history(username)
    if not status_history:
        raise HTTPException(status_code=404, detail=f"用户 '{username}' 的状态历史未找到")
    
    # 限制返回数量
    status_history = status_history[:limit]
    
    # 转换为响应模型
    result = []
    for record in status_history:
        result.append(StatusHistoryItem(**record))
    
    return result


@app.post("/api/crawl", response_model=UserInfoResponse)
async def crawl_user(url: str = Query(..., description="Steam用户URL")):
    """爬取指定URL的用户信息"""
    if not url.startswith('https://steamcommunity.com/'):
        raise HTTPException(
            status_code=400,
            detail="URL必须是Steam社区链接 (https://steamcommunity.com/)"
        )
    
    print(f"[API] 开始爬取: {url}")
    user_info = crawler.crawl_user(url)
    
    if not user_info:
        raise HTTPException(status_code=500, detail="爬取失败，请检查URL或网络连接")
    
    # 添加时间戳
    timestamp = datetime.now().isoformat()
    user_info['crawl_metadata'] = {
        'timestamp': timestamp,
        'url': url,
        'tag': 'api_crawl'
    }
    
    # 保存到文件（使用scheduled_crawler的存储逻辑）
    if 'basic_info' in user_info and 'username' in user_info['basic_info']:
        username = user_info['basic_info']['username']
        import re
        safe_username = re.sub(r'[^\w\s-]', '', username).strip()
        safe_username = re.sub(r'[-\s]+', '_', safe_username)
        
        # 按日期组织文件
        date_str = datetime.now().strftime('%Y%m%d')
        time_str = datetime.now().strftime('%H%M%S')
        
        # 创建用户目录
        data_dir = "user_data"
        user_dir = os.path.join(data_dir, safe_username)
        os.makedirs(user_dir, exist_ok=True)
        
        # 保存文件
        filename = f"{safe_username}_{date_str}_{time_str}_api.json"
        filepath = os.path.join(user_dir, filename)
        
        crawler.save_to_json(user_info, filepath)
        
        # 更新历史记录
        history_file = os.path.join(data_dir, "crawl_history.json")
        history = {"crawls": []}
        if os.path.exists(history_file):
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            except:
                pass
        
        history_entry = {
            'timestamp': timestamp,
            'url': url,
            'username': username,
            'tag': 'api_crawl',
            'filepath': filepath,
            'status': user_info.get('basic_info', {}).get('status', 'Unknown')
        }
        
        history['crawls'].append(history_entry)
        
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    
    return UserInfoResponse(**user_info)


@app.get("/api/crawl/latest", response_model=List[CrawlHistoryItem])
async def get_latest_crawls(limit: int = Query(10, ge=1, le=50)):
    """获取最新的爬取记录"""
    history = history_analyzer.load_history()
    crawls = history.get('crawls', [])
    
    # 按时间排序（最新的在前）
    crawls.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    
    # 限制返回数量
    crawls = crawls[:limit]
    
    # 转换为响应模型
    result = []
    for crawl in crawls:
        result.append(CrawlHistoryItem(**crawl))
    
    return result


@app.get("/api/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "steam-crawler-api"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
