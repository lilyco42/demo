"""
历史记录工具 - 查看爬取历史和在线状态变化
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Any


class HistoryAnalyzer:
    def __init__(self, data_dir: str = "user_data"):
        self.data_dir = data_dir
        self.history_file = os.path.join(data_dir, "crawl_history.json")
        
    def load_history(self) -> Dict[str, Any]:
        """加载历史记录"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {"crawls": []}
        return {"crawls": []}
    
    def list_users(self) -> List[str]:
        """列出所有爬取过的用户"""
        history = self.load_history()
        users = set()
        for crawl in history.get('crawls', []):
            if 'username' in crawl:
                users.add(crawl['username'])
        return sorted(list(users))
    
    def get_user_crawls(self, username: str) -> List[Dict[str, Any]]:
        """获取指定用户的所有爬取记录"""
        history = self.load_history()
        user_crawls = []
        for crawl in history.get('crawls', []):
            if crawl.get('username') == username:
                user_crawls.append(crawl)
        # 按时间排序（最新的在前）
        user_crawls.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        return user_crawls
    
    def get_status_history(self, username: str) -> List[Dict[str, Any]]:
        """获取用户的在线状态历史"""
        crawls = self.get_user_crawls(username)
        status_history = []
        for crawl in crawls:
            if 'status' in crawl and 'timestamp' in crawl:
                # 解析时间戳
                try:
                    dt = datetime.fromisoformat(crawl['timestamp'].replace('Z', '+00:00'))
                    time_str = dt.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    time_str = crawl['timestamp']
                
                status_history.append({
                    'time': time_str,
                    'status': crawl['status'],
                    'tag': crawl.get('tag', 'unknown')
                })
        return status_history
    
    def print_user_summary(self, username: str):
        """打印用户摘要"""
        crawls = self.get_user_crawls(username)
        if not crawls:
            print(f"用户 '{username}' 没有爬取记录")
            return
        
        print(f"\n{'='*60}")
        print(f"用户: {username}")
        print(f"总爬取次数: {len(crawls)}")
        print(f"{'='*60}")
        
        # 最新一次爬取的信息
        latest = crawls[0]
        print(f"\n最新爬取 ({latest.get('timestamp', 'N/A')}):")
        print(f"  状态: {latest.get('status', 'N/A')}")
        print(f"  标签: {latest.get('tag', 'N/A')}")
        print(f"  文件: {latest.get('filepath', 'N/A')}")
        
        # 状态变化
        status_history = self.get_status_history(username)
        if status_history:
            print(f"\n在线状态历史 ({len(status_history)} 次记录):")
            for i, record in enumerate(status_history[:10], 1):  # 显示最近10次
                print(f"  {i}. {record['time']} - {record['status']} ({record['tag']})")
            
            if len(status_history) > 10:
                print(f"  ... 还有 {len(status_history) - 10} 次记录")
        
        # 时间分布
        if len(crawls) > 1:
            first_crawl = crawls[-1]
            last_crawl = crawls[0]
            try:
                first_time = datetime.fromisoformat(first_crawl['timestamp'].replace('Z', '+00:00'))
                last_time = datetime.fromisoformat(last_crawl['timestamp'].replace('Z', '+00:00'))
                time_span = last_time - first_time
                print(f"\n时间跨度: {time_span.days} 天 {time_span.seconds//3600} 小时")
                avg_interval = time_span.total_seconds() / max(1, len(crawls)-1)
                print(f"平均间隔: {avg_interval/3600:.1f} 小时")
            except:
                pass
    
    def print_all_users(self):
        """打印所有用户摘要"""
        users = self.list_users()
        if not users:
            print("没有找到任何用户记录")
            return
        
        print(f"\n{'='*60}")
        print(f"总用户数: {len(users)}")
        print(f"{'='*60}")
        
        for username in users:
            crawls = self.get_user_crawls(username)
            latest = crawls[0] if crawls else {}
            latest_status = latest.get('status', 'N/A')
            latest_time = latest.get('timestamp', 'N/A')[:19] if latest.get('timestamp') else 'N/A'
            
            print(f"\n{username}:")
            print(f"  爬取次数: {len(crawls)}")
            print(f"  最新状态: {latest_status}")
            print(f"  最新时间: {latest_time}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Steam爬虫历史记录分析工具')
    parser.add_argument('--user', help='指定用户名查看详细信息')
    parser.add_argument('--list', action='store_true', help='列出所有用户')
    parser.add_argument('--status', action='store_true', help='显示在线状态历史')
    
    args = parser.parse_args()
    
    analyzer = HistoryAnalyzer()
    
    if args.user:
        if args.status:
            # 显示状态历史
            status_history = analyzer.get_status_history(args.user)
            if status_history:
                print(f"\n{args.user} 的在线状态历史:")
                print(f"{'时间':<20} {'状态':<20} {'标签':<10}")
                print("-" * 50)
                for record in status_history:
                    print(f"{record['time']:<20} {record['status']:<20} {record['tag']:<10}")
            else:
                print(f"用户 '{args.user}' 没有状态记录")
        else:
            # 显示用户摘要
            analyzer.print_user_summary(args.user)
    elif args.list:
        # 列出所有用户
        analyzer.print_all_users()
    else:
        # 默认显示所有用户
        analyzer.print_all_users()


if __name__ == "__main__":
    main()
