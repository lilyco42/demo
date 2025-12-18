"""
Steam用户信息爬虫 - 命令行接口
用法: python crawl_user.py [URL]
"""
import sys
import json
from user_info_crawler import SteamUserCrawler


def main():
    # 获取URL参数
    if len(sys.argv) > 1:
        url = sys.argv[1]
        # 验证URL格式
        if not url.startswith('https://steamcommunity.com/'):
            print("错误: URL必须是Steam社区链接 (https://steamcommunity.com/)")
            print("示例: https://steamcommunity.com/profiles/76561199079403495")
            print("或: https://steamcommunity.com/id/用户名")
            return
    else:
        # 使用默认URL
        url = 'https://steamcommunity.com/profiles/76561199079403495'
        print(f"未提供URL，使用默认URL: {url}")
    
    # 创建爬虫实例
    crawler = SteamUserCrawler()
    
    # 爬取用户信息
    print(f"\n开始爬取用户信息...")
    user_info = crawler.crawl_user(url)
    
    if user_info:
        # 打印摘要
        crawler.print_summary(user_info)
        
        # 生成文件名
        if 'basic_info' in user_info and 'username' in user_info['basic_info']:
            username = user_info['basic_info']['username']
            # 清理文件名
            import re
            safe_username = re.sub(r'[^\w\s-]', '', username).strip()
            safe_username = re.sub(r'[-\s]+', '_', safe_username)
            filename = f"steam_user_{safe_username}.json"
        else:
            # 从URL提取ID作为文件名
            import re
            steam_id_match = re.search(r'profiles/(\d+)', url)
            if steam_id_match:
                filename = f"steam_user_{steam_id_match.group(1)}.json"
            else:
                filename = "steam_user_info.json"
        
        # 保存到JSON文件
        crawler.save_to_json(user_info, filename)
        
        print(f"\n详细信息已保存到: {filename}")
        print("爬取完成！")
        
        # 显示文件位置
        import os
        print(f"文件路径: {os.path.abspath(filename)}")
    else:
        print("爬取失败！请检查URL或网络连接。")


if __name__ == "__main__":
    main()
