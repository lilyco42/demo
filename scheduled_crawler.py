"""
定时爬虫 - 支持定时任务和多时间存储
"""
import time
import schedule
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from user_info_crawler import SteamUserCrawler


class ScheduledSteamCrawler:
    def __init__(self, data_dir: str = "user_data"):
        """
        初始化定时爬虫
        
        Args:
            data_dir: 数据存储目录
        """
        self.crawler = SteamUserCrawler()
        self.data_dir = data_dir
        self.history_file = os.path.join(data_dir, "crawl_history.json")
        
        # 创建数据目录
        os.makedirs(data_dir, exist_ok=True)
        
        # 初始化历史记录
        self.history = self._load_history()
    
    def _load_history(self) -> Dict[str, Any]:
        """加载爬取历史记录"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {"crawls": []}
        return {"crawls": []}
    
    def _save_history(self):
        """保存爬取历史记录"""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def crawl_and_store(self, url: str, tag: str = "default") -> Optional[Dict[str, Any]]:
        """
        爬取用户信息并存储
        
        Args:
            url: Steam用户URL
            tag: 本次爬取的标签（用于区分不同目的的爬取）
        
        Returns:
            用户信息字典，如果爬取失败则返回None
        """
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始爬取: {url}")
        
        user_info = self.crawler.crawl_user(url)
        
        if user_info:
            # 添加时间戳和标签
            timestamp = datetime.now().isoformat()
            user_info['crawl_metadata'] = {
                'timestamp': timestamp,
                'url': url,
                'tag': tag
            }
            
            # 生成文件名
            if 'basic_info' in user_info and 'username' in user_info['basic_info']:
                username = user_info['basic_info']['username']
                import re
                safe_username = re.sub(r'[^\w\s-]', '', username).strip()
                safe_username = re.sub(r'[-\s]+', '_', safe_username)
                
                # 按日期组织文件
                date_str = datetime.now().strftime('%Y%m%d')
                time_str = datetime.now().strftime('%H%M%S')
                
                # 创建用户目录
                user_dir = os.path.join(self.data_dir, safe_username)
                os.makedirs(user_dir, exist_ok=True)
                
                # 保存文件
                filename = f"{safe_username}_{date_str}_{time_str}_{tag}.json"
                filepath = os.path.join(user_dir, filename)
                
                self.crawler.save_to_json(user_info, filepath)
                
                # 更新历史记录
                history_entry = {
                    'timestamp': timestamp,
                    'url': url,
                    'username': username,
                    'tag': tag,
                    'filepath': filepath,
                    'status': user_info.get('basic_info', {}).get('status', 'Unknown')
                }
                
                self.history['crawls'].append(history_entry)
                self._save_history()
                
                # 打印摘要（包含在线状态）
                self._print_enhanced_summary(user_info)
                
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 爬取完成，数据已保存到: {filepath}")
                return user_info
        else:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 爬取失败")
            return None
    
    def _print_enhanced_summary(self, user_info: Dict[str, Any]):
        """打印增强的摘要信息（包含在线状态）"""
        print("\n" + "="*60)
        print(f"Steam用户信息摘要 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        basic = user_info.get('basic_info', {})
        stats = user_info.get('stats', {})
        
        print(f"用户名: {basic.get('username', 'N/A')}")
        print(f"Steam ID: {basic.get('steam_id', 'N/A')}")
        print(f"等级: {basic.get('level', 'N/A')}")
        print(f"在线状态: {basic.get('status', 'N/A')}")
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
    
    def schedule_crawl(self, url: str, interval_minutes: int = 60, tag: str = "scheduled"):
        """
        安排定时爬取任务
        
        Args:
            url: Steam用户URL
            interval_minutes: 爬取间隔（分钟）
            tag: 任务标签
        """
        print(f"安排定时爬取任务:")
        print(f"  URL: {url}")
        print(f"  间隔: 每 {interval_minutes} 分钟")
        print(f"  标签: {tag}")
        print(f"  开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        def job():
            self.crawl_and_store(url, tag)
        
        # 安排任务
        schedule.every(interval_minutes).minutes.do(job)
        
        # 立即执行一次
        job()
        
        print("定时任务已安排，按 Ctrl+C 停止")
    
    def run_scheduled(self):
        """运行调度器"""
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n定时任务已停止")
    
    def get_user_history(self, username: str) -> list:
        """获取用户的爬取历史"""
        user_history = []
        for crawl in self.history.get('crawls', []):
            if crawl.get('username') == username:
                user_history.append(crawl)
        return user_history
    
    def get_status_history(self, username: str) -> list:
        """获取用户的在线状态历史"""
        status_history = []
        for crawl in self.history.get('crawls', []):
            if crawl.get('username') == username and 'status' in crawl:
                status_history.append({
                    'timestamp': crawl['timestamp'],
                    'status': crawl['status']
                })
        return status_history


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Steam用户定时爬虫')
    parser.add_argument('url', nargs='?', default='https://steamcommunity.com/profiles/76561199079403495',
                       help='Steam用户URL (默认: https://steamcommunity.com/profiles/76561199079403495)')
    parser.add_argument('--interval', type=int, default=60,
                       help='爬取间隔（分钟，默认: 60）')
    parser.add_argument('--tag', default='scheduled',
                       help='任务标签（默认: scheduled）')
    parser.add_argument('--once', action='store_true',
                       help='只执行一次，不安排定时任务')
    
    args = parser.parse_args()
    
    # 创建定时爬虫
    scheduled_crawler = ScheduledSteamCrawler()
    
    if args.once:
        # 只执行一次
        scheduled_crawler.crawl_and_store(args.url, args.tag)
    else:
        # 安排定时任务
        scheduled_crawler.schedule_crawl(args.url, args.interval, args.tag)
        scheduled_crawler.run_scheduled()


if __name__ == "__main__":
    main()
