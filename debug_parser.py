"""
调试解析器 - 分析Steam页面结构
"""
import requests
from bs4 import BeautifulSoup
import re

def fetch_and_analyze(url):
    """获取页面并分析结构"""
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    
    print(f"获取页面: {url}")
    response = session.get(url, timeout=10)
    
    if response.status_code != 200:
        print(f"请求失败: {response.status_code}")
        return
    
    html = response.text
    soup = BeautifulSoup(html, 'html.parser')
    
    print("\n1. 查找Steam ID...")
    # 方法1: 从URL提取
    steam_id_match = re.search(r'profiles/(\d+)', url)
    if steam_id_match:
        print(f"  从URL提取: {steam_id_match.group(1)}")
    
    # 方法2: 从meta标签提取
    profile_url = soup.find('meta', property='og:url')
    if profile_url and profile_url.get('content'):
        url_content = profile_url['content']
        print(f"  og:url: {url_content}")
        steam_id_match = re.search(r'profiles/(\d+)', url_content)
        if steam_id_match:
            print(f"  从og:url提取: {steam_id_match.group(1)}")
    
    print("\n2. 查找等级...")
    # 查找等级元素
    level_elem = soup.find('div', class_='friendPlayerLevelNum')
    if level_elem:
        print(f"  friendPlayerLevelNum找到: {level_elem.text.strip()}")
    else:
        print("  未找到friendPlayerLevelNum")
        # 尝试其他选择器
        level_spans = soup.find_all('span', class_='friendPlayerLevelNum')
        for i, span in enumerate(level_spans):
            print(f"  span.friendPlayerLevelNum[{i}]: {span.text.strip()}")
    
    print("\n3. 查找用户名...")
    persona_name_elem = soup.find('span', class_='actual_persona_name')
    if persona_name_elem:
        print(f"  actual_persona_name找到: {persona_name_elem.text.strip()}")
    
    print("\n4. 查找个人简介...")
    summary_elem = soup.find('div', class_='profile_summary')
    if summary_elem:
        summary_text = summary_elem.get_text(strip=True)
        print(f"  profile_summary找到: {summary_text[:100]}...")
    
    print("\n5. 查找地理位置...")
    location_elem = soup.find('div', class_='header_location')
    if location_elem:
        location_text = location_elem.get_text(strip=True)
        print(f"  header_location找到: {location_text}")
    
    print("\n6. 查找加入日期...")
    badge_icons = soup.find_all('div', class_='favorite_badge_icon')
    for i, badge in enumerate(badge_icons):
        tooltip_html = badge.get('data-tooltip-html')
        if tooltip_html and 'Member since' in str(tooltip_html):
            tooltip = str(tooltip_html)
            print(f"  徽章[{i}] tooltip: {tooltip}")
            date_match = re.search(r'Member since (.+?)\.', tooltip)
            if date_match:
                print(f"  加入日期: {date_match.group(1)}")
    
    # 保存HTML片段以供检查
    with open('debug_output.html', 'w', encoding='utf-8') as f:
        f.write(str(soup.prettify()[:5000]))  # 只保存前5000字符
    
    print("\nHTML片段已保存到: debug_output.html")

if __name__ == "__main__":
    url = 'https://steamcommunity.com/profiles/76561199079403495'
    fetch_and_analyze(url)
