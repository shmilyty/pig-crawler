import requests
from bs4 import BeautifulSoup
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import time
import random

# --- 1. 配置与请求部分 ---
# 注意：在实际请求前，请检查网站的 https://site.com/robots.txt
BASE_URL = "https://pighub.top"  # 替换为目标URL
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}


def fetch_page(url):
    """发送请求获取页面内容"""
    try:
        # 添加随机延时，避免对服务器造成过大压力 (Ethical Scraping)
        time.sleep(random.uniform(1, 3))
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"请求失败: {e}")
        return None


def parse_html(html, base_url="https://www.pighub.top"):
    """
    根据提供的截图结构解析 HTML
    """
    soup = BeautifulSoup(html, 'html.parser')
    data_list = []

    # 1. 查找所有 class 为 gallery-item 的 div
    items = soup.find_all('div', class_='gallery-item')

    for item in items:
        try:
            # --- 提取标题 ---
            # 结构: <h3 class="gallery-title">金翅猪</h3>
            title_tag = item.find('h3', class_='gallery-title')
            title = title_tag.get_text(strip=True) if title_tag else "未知标题"

            # --- 提取图片链接 ---
            # 结构: <img ... src="/data/金翅猪.jpg" ...>
            img_tag = item.find('img', class_='gallery-image')
            if img_tag and img_tag.get('src'):
                img_src = img_tag['src']
                # 图片中 src 是 "/data/..." 这种相对路径，需要拼接域名
                if not img_src.startswith('http'):
                    img_url = base_url + img_src
                else:
                    img_url = img_src
            else:
                img_url = None

            # --- 提取浏览量 ---
            # 结构: <span class="view-count">... 2108 </span>
            # 注意：get_text(strip=True) 会自动去除 SVG 标签和空格，只保留文本 "2108"
            views_tag = item.find('span', class_='view-count')
            views_str = views_tag.get_text(strip=True) if views_tag else "0"
            # 简单清洗数据，防止由 "2k" 等格式导致的转换错误，这里假设全是数字
            views = int(views_str) if views_str.isdigit() else 0

            # --- 提取下载量 ---
            # 结构: ... <span class="download-count">60</span> ...
            downloads_tag = item.find('span', class_='download-count')
            downloads_str = downloads_tag.get_text(strip=True) if downloads_tag else "0"
            downloads = int(downloads_str) if downloads_str.isdigit() else 0
            print(title, img_url, views, downloads)
            data_list.append({
                'title': title,
                'img_url': img_url,
                'views': views,
                'downloads': downloads
            })

        except Exception as e:
            print(f"解析出错: {e}, 跳过该项")
            continue

    return data_list


# --- 2. 数据分析与可视化部分 ---

def analyze_and_visualize(data_list):
    """使用 Pandas 和 Matplotlib 进行分析"""
    if not data_list:
        print("没有数据可分析")
        return

    # 转换为 DataFrame
    df = pd.DataFrame(data_list)

    # 简单的统计描述
    print("--- 数据概览 ---")
    print(df.describe())

    # 设置中文字体 (防止乱码，根据系统调整，Windows通常用 SimHei, Mac用 Arial Unicode MS)
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False

    # 图表 1: 浏览量与下载量的散点图 (相关性分析)
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='views', y='downloads', alpha=0.6)
    plt.title('图片浏览量与下载量分布关系')
    plt.xlabel('浏览量')
    plt.ylabel('下载量')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.show()

    # 图表 2: 热门图片 Top 10 (按下载量)
    top_10 = df.sort_values(by='downloads', ascending=False).head(10)

    plt.figure(figsize=(12, 6))
    sns.barplot(data=top_10, x='downloads', y='title', hue='title', palette='viridis', legend=False)
    plt.title('下载量最高的 Top 10 图片')
    plt.xlabel('下载次数')
    plt.show()


# --- 主程序入口 ---
if __name__ == "__main__":
    # 模拟数据 (因为没有实际爬取，这里生成假数据演示可视化效果)
    # mock_data = []
    # for i in range(50):
    #     mock_data.append({
    #         'title': f'图片_{i}',
    #         'img_url': f'http://img.com/{i}.jpg',
    #         'views': random.randint(100, 5000),
    #         'downloads': random.randint(10, 1000)
    #     })

    # 实际运行时，你会调用:
    html = fetch_page(BASE_URL)
    print(html)
    real_data = parse_html(html)
    analyze_and_visualize(real_data)

    # 演示可视化
    # analyze_and_visualize(mock_data)