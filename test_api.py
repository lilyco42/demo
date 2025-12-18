"""
测试FastAPI接口
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """测试健康检查端点"""
    print("测试健康检查端点...")
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    print()

def test_get_users():
    """测试获取用户列表"""
    print("测试获取用户列表...")
    response = requests.get(f"{BASE_URL}/api/users")
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        users = response.json()
        print(f"用户数量: {len(users)}")
        for user in users:
            print(f"  - {user['username']}: {user['crawl_count']} 次爬取, 最新状态: {user['latest_status']}")
    else:
        print(f"错误: {response.text}")
    print()

def test_get_user_info():
    """测试获取用户信息"""
    print("测试获取用户信息...")
    username = "和泉妃爱我的菜"
    # URL编码用户名
    import urllib.parse
    encoded_username = urllib.parse.quote(username)
    response = requests.get(f"{BASE_URL}/api/user/{encoded_username}")
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        user_info = response.json()
        basic = user_info['basic_info']
        print(f"用户名: {basic['username']}")
        print(f"Steam ID: {basic['steam_id']}")
        print(f"等级: {basic['level']}")
        print(f"在线状态: {basic['status']}")
        print(f"所在地: {basic['location']}")
        print(f"加入时间: {basic['member_since']}")
        print(f"个人简介: {basic['summary'][:50]}...")
        
        stats = user_info['stats']
        print(f"徽章数量: {stats['badges_count']}")
        print(f"游戏数量: {stats['games_count']}")
        print(f"最近两周游戏时间: {stats['recent_playtime']}")
        
        print(f"最近活动: {len(user_info['recent_activity'])} 个游戏")
        print(f"徽章: {len(user_info['badges'])} 个")
    else:
        print(f"错误: {response.text}")
    print()

def test_get_user_history():
    """测试获取用户历史"""
    print("测试获取用户历史...")
    username = "和泉妃爱我的菜"
    import urllib.parse
    encoded_username = urllib.parse.quote(username)
    response = requests.get(f"{BASE_URL}/api/user/{encoded_username}/history?limit=3")
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        history = response.json()
        print(f"历史记录数量: {len(history)}")
        for i, item in enumerate(history, 1):
            print(f"  {i}. {item['timestamp'][:19]} - {item['status']} ({item['tag']})")
    else:
        print(f"错误: {response.text}")
    print()

def test_get_status_history():
    """测试获取状态历史"""
    print("测试获取状态历史...")
    username = "和泉妃爱我的菜"
    import urllib.parse
    encoded_username = urllib.parse.quote(username)
    response = requests.get(f"{BASE_URL}/api/user/{encoded_username}/status-history?limit=5")
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        status_history = response.json()
        print(f"状态历史数量: {len(status_history)}")
        for i, item in enumerate(status_history, 1):
            print(f"  {i}. {item['time']} - {item['status']}")
    else:
        print(f"错误: {response.text}")
    print()

def test_crawl_user():
    """测试爬取用户"""
    print("测试爬取用户...")
    url = "https://steamcommunity.com/profiles/76561199079403495"
    import urllib.parse
    encoded_url = urllib.parse.quote(url)
    response = requests.post(f"{BASE_URL}/api/crawl?url={encoded_url}")
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"爬取成功!")
        print(f"用户名: {result['basic_info']['username']}")
        print(f"在线状态: {result['basic_info']['status']}")
        print(f"爬取时间: {result['crawl_metadata']['timestamp']}")
    else:
        print(f"错误: {response.text}")
    print()

def test_get_latest_crawls():
    """测试获取最新爬取记录"""
    print("测试获取最新爬取记录...")
    response = requests.get(f"{BASE_URL}/api/crawl/latest?limit=3")
    print(f"状态码: {response.status_code}")
    if response.status_code == 200:
        crawls = response.json()
        print(f"最新爬取记录: {len(crawls)} 条")
        for i, crawl in enumerate(crawls, 1):
            print(f"  {i}. {crawl['timestamp'][:19]} - {crawl['username']} - {crawl['status']}")
    else:
        print(f"错误: {response.text}")
    print()

def main():
    """主测试函数"""
    print("=" * 60)
    print("Steam爬虫API测试")
    print("=" * 60)
    print()
    
    try:
        test_health()
        test_get_users()
        test_get_user_info()
        test_get_user_history()
        test_get_status_history()
        test_crawl_user()
        test_get_latest_crawls()
        
        print("=" * 60)
        print("所有测试完成!")
        print(f"API文档: {BASE_URL}/docs")
        print(f"API首页: {BASE_URL}/")
        
    except requests.exceptions.ConnectionError:
        print("错误: 无法连接到API服务器，请确保服务器正在运行")
        print("运行命令: python web_api.py")
    except Exception as e:
        print(f"测试过程中发生错误: {e}")

if __name__ == "__main__":
    main()
