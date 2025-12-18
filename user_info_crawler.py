"""
Steam用户信息爬虫
从Steam社区页面提取用户结构化信息
"""
import requests
from bs4 import BeautifulSoup
import json
import re
from typing import Dict, Any, Optional, List


class SteamUserCrawler:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def fetch_user_page(self, url: str) -> Optional[str]:
        """获取用户页面HTML"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"请求失败: {e}")
            return None
    
    def parse_user_info(self, html: str) -> Dict[str, Any]:
        """解析用户信息"""
        soup = BeautifulSoup(html, 'html.parser')
        
        user_info = {
            'basic_info': {},
            'stats': {},
            'recent_activity': [],
            'badges': [],
            'games': {}
        }
        
        # 提取基本信息
        self._extract_basic_info(soup, user_info)
        
        # 提取统计信息
        self._extract_stats(soup, user_info)
        
        # 提取最近活动
        self._extract_recent_activity(soup, user_info)
        
        # 提取徽章信息
        self._extract_badges(soup, user_info)
        
        # 提取游戏信息
        self._extract_games_info(soup, user_info)
        
        return user_info
    
    def _extract_basic_info(self, soup: BeautifulSoup, user_info: Dict[str, Any]):
        """提取基本信息"""
        basic_info = user_info['basic_info']
        
        # 用户名
        persona_name_elem = soup.find('span', class_='actual_persona_name')
        basic_info['username'] = persona_name_elem.text.strip() if persona_name_elem else None
        
        # Steam ID (从URL或页面中提取)
        # 首先尝试从og:url提取
        profile_url = soup.find('meta', property='og:url')
        if profile_url and profile_url.get('content'):
            url = profile_url['content']
            steam_id_match = re.search(r'profiles/(\d+)', url)
            if steam_id_match:
                basic_info['steam_id'] = steam_id_match.group(1)
        
        # 如果还没有Steam ID，尝试从页面中的其他位置提取
        if 'steam_id' not in basic_info or not basic_info['steam_id']:
            # 查找包含Steam ID的脚本或元素
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string and 'steamid' in script.string:
                    steamid_match = re.search(r'"steamid"\s*:\s*"(\d+)"', script.string)
                    if steamid_match:
                        basic_info['steam_id'] = steamid_match.group(1)
                        break
        
        # 个人简介
        summary_elem = soup.find('div', class_='profile_summary')
        if summary_elem:
            # 移除HTML标签，保留文本
            summary_text = summary_elem.get_text(strip=True)
            basic_info['summary'] = summary_text
        
        # 等级 - 查找span元素
        level_elem = soup.find('span', class_='friendPlayerLevelNum')
        if level_elem:
            basic_info['level'] = level_elem.text.strip()
        else:
            # 也尝试div元素作为备选
            level_elem_div = soup.find('div', class_='friendPlayerLevelNum')
            if level_elem_div:
                basic_info['level'] = level_elem_div.text.strip()
        
        # 地理位置
        location_elem = soup.find('div', class_='header_location')
        if location_elem:
            # 移除国旗图片，只保留文本
            location_text = location_elem.get_text(strip=True)
            basic_info['location'] = location_text
        
        # 加入日期 (从Years of Service徽章中提取)
        # 查找所有徽章，然后检查tooltip
        badge_icons = soup.find_all('div', class_='favorite_badge_icon')
        for badge in badge_icons:
            tooltip_html = badge.get('data-tooltip-html')
            if tooltip_html and 'Member since' in str(tooltip_html):
                tooltip = str(tooltip_html)
                date_match = re.search(r'Member since (.+?)\.', tooltip)
                if date_match:
                    basic_info['member_since'] = date_match.group(1)
                    break
        
        # 在线状态
        status_elem = soup.find('div', class_='profile_in_game_header')
        if status_elem:
            basic_info['status'] = status_elem.text.strip()
        else:
            # 尝试其他选择器
            profile_status = soup.find('div', class_='profile_in_game')
            if profile_status:
                status_header = profile_status.find('div', class_='profile_in_game_header')
                if status_header:
                    basic_info['status'] = status_header.text.strip()
    
    def _extract_stats(self, soup: BeautifulSoup, user_info: Dict[str, Any]):
        """提取统计信息"""
        stats = user_info['stats']
        
        # 徽章数量 - 查找包含badges的链接
        for link in soup.find_all('a', href=True):
            if 'badges' in link['href']:
                badges_count = link.find('span', class_='profile_count_link_total')
                if badges_count:
                    stats['badges_count'] = badges_count.text.strip()
                    break
        
        # 游戏数量 - 查找包含games和tab=all的链接
        for link in soup.find_all('a', href=True):
            if 'games' in link['href'] and 'tab=all' in link['href']:
                games_count = link.find('span', class_='profile_count_link_total')
                if games_count:
                    stats['games_count'] = games_count.text.strip()
                    break
        
        # 最近两周游戏时间
        recent_playtime = soup.find('div', class_='recentgame_recentplaytime')
        if recent_playtime:
            playtime_text = recent_playtime.find('div')
            if playtime_text:
                stats['recent_playtime'] = playtime_text.text.strip()
    
    def _extract_recent_activity(self, soup: BeautifulSoup, user_info: Dict[str, Any]):
        """提取最近活动"""
        recent_games = soup.find_all('div', class_='recent_game')
        
        for game in recent_games:
            game_info = {}
            
            # 游戏名称
            game_name_elem = game.find('div', class_='game_name')
            if game_name_elem and game_name_elem.find('a'):
                game_info['name'] = game_name_elem.find('a').text.strip()
            
            # 游戏详情 (游戏时间、最后游玩时间)
            game_details = game.find('div', class_='game_info_details')
            if game_details:
                details_text = game_details.get_text(separator='\n', strip=True)
                lines = details_text.split('\n')
                for line in lines:
                    if 'hrs on record' in line:
                        game_info['total_playtime'] = line
                    elif 'last played' in line:
                        game_info['last_played'] = line
            
            # 成就进度
            achievement_summary = game.find('span', class_='game_info_achievement_summary')
            if achievement_summary:
                achievement_text = achievement_summary.get_text(strip=True)
                game_info['achievements'] = achievement_text
            
            if game_info:
                user_info['recent_activity'].append(game_info)
    
    def _extract_badges(self, soup: BeautifulSoup, user_info: Dict[str, Any]):
        """提取徽章信息"""
        badge_elements = soup.find_all('div', class_='profile_badges_badge')
        
        for badge in badge_elements:
            badge_info = {}
            
            # 徽章图标
            icon = badge.find('img', class_='badge_icon')
            if icon:
                badge_info['icon_url'] = icon.get('src')
            
            # 徽章名称 (从tooltip中提取)
            tooltip_html = badge.get('data-tooltip-html')
            if tooltip_html:
                tooltip = str(tooltip_html)
                # 提取徽章名称 (第一个<br>之前的内容)
                name_match = re.match(r'^([^<]+)', tooltip)
                if name_match:
                    badge_info['name'] = name_match.group(1).strip()
                
                # 提取描述信息
                badge_info['description'] = tooltip.replace('<br>', '\n')
            
            if badge_info:
                user_info['badges'].append(badge_info)
    
    def _extract_games_info(self, soup: BeautifulSoup, user_info: Dict[str, Any]):
        """提取游戏信息"""
        games_info = user_info['games']
        
        # 从最近活动中提取游戏信息
        recent_games = soup.find_all('div', class_='recent_game')
        games_info['recent_count'] = len(recent_games)
        
        # 提取所有游戏链接中的游戏数量
        for link in soup.find_all('a', href=True):
            if 'games' in link['href'] and 'tab=all' in link['href']:
                games_count_span = link.find('span', class_='profile_count_link_total')
                if games_count_span:
                    games_info['total_count'] = games_count_span.text.strip()
                    break
    
    def crawl_user(self, url: str) -> Optional[Dict[str, Any]]:
        """主爬取函数"""
        print(f"正在爬取: {url}")
        
        html = self.fetch_user_page(url)
        if not html:
            print("无法获取页面内容")
            return None
        
        print("页面获取成功，开始解析...")
        user_info = self.parse_user_info(html)
        
        return user_info
    
    def save_to_json(self, user_info: Dict[str, Any], filename: str = 'user_info.json'):
        """保存为JSON文件"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(user_info, f, ensure_ascii=False, indent=2)
        print(f"用户信息已保存到: {filename}")
    
    def print_summary(self, user_info: Dict[str, Any]):
        """打印用户信息摘要"""
        print("\n" + "="*50)
        print("Steam用户信息摘要")
        print("="*50)
        
        basic = user_info.get('basic_info', {})
        stats = user_info.get('stats', {})
        
        print(f"用户名: {basic.get('username', 'N/A')}")
        print(f"Steam ID: {basic.get('steam_id', 'N/A')}")
        print(f"等级: {basic.get('level', 'N/A')}")
        print(f"所在地: {basic.get('location', 'N/A')}")
        print(f"加入时间: {basic.get('member_since', 'N/A')}")
        print(f"个人简介: {basic.get('summary', 'N/A')[:100]}...")
        print(f"徽章数量: {stats.get('badges_count', 'N/A')}")
        print(f"游戏数量: {stats.get('games_count', 'N/A')}")
        print(f"最近两周游戏时间: {stats.get('recent_playtime', 'N/A')}")
        
        recent_activity = user_info.get('recent_activity', [])
        print(f"\n最近活动 ({len(recent_activity)}个游戏):")
        for i, game in enumerate(recent_activity[:3], 1):
            print(f"  {i}. {game.get('name', '未知游戏')}")
            if 'total_playtime' in game:
                print(f"     总游戏时间: {game['total_playtime']}")
            if 'last_played' in game:
                print(f"     最后游玩: {game['last_played']}")
        
        badges = user_info.get('badges', [])
        print(f"\n徽章 ({len(badges)}个):")
        for i, badge in enumerate(badges[:3], 1):
            print(f"  {i}. {badge.get('name', '未知徽章')}")


def main():
    """主函数"""
    # 使用示例URL
    url = 'https://steamcommunity.com/profiles/76561199079403495'
    
    # 创建爬虫实例
    crawler = SteamUserCrawler()
    
    # 爬取用户信息
    user_info = crawler.crawl_user(url)
    
    if user_info:
        # 打印摘要
        crawler.print_summary(user_info)
        
        # 保存到JSON文件
        crawler.save_to_json(user_info, 'steam_user_info.json')
        
        # 同时保存到HTML文件以供参考
        with open('steam_user_page.html', 'w', encoding='utf-8') as f:
            # 这里可以保存原始HTML，但我们已经有了sogou.html
            pass
        
        print("\n爬取完成！")
    else:
        print("爬取失败！")


if __name__ == "__main__":
    main()
