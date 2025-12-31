import time
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# --- 1. 配置与爬取部分 (Selenium) ---

def fetch_dynamic_page(url):
    """
    使用 Selenium 模拟浏览器加载页面，支持动态渲染的内容
    """
    print(f"正在启动浏览器访问: {url}")

    # 配置浏览器选项
    options = webdriver.ChromeOptions()
    # options.add_argument('--headless')  # 如果不想看到浏览器弹窗，可以取消注释这行（无头模式）
    options.add_argument('--disable-gpu')
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36")

    # 初始化浏览器
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        driver.get(url)

        # 【关键步骤】等待页面中的 .gallery-item 元素加载出来
        # 最多等待 20 秒，如果数据出来了就立刻继续，不用傻等
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CLASS_NAME, "gallery-item"))
        )

        # 可选：如果想爬取更多，可以在这里添加模拟滚动的代码
        # driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        # time.sleep(2)

        # 获取渲染后的网页源代码
        page_source = driver.page_source
        print("页面加载成功，已获取动态HTML")
        return page_source

    except Exception as e:
        print(f"Selenium 抓取失败: {e}")
        return None
    finally:
        driver.quit()  # 关闭浏览器


def parse_html(html, base_url="https://www.pighub.top"):
    """
    解析 HTML (逻辑保持不变，因为结构是一样的)
    """
    soup = BeautifulSoup(html, 'html.parser')
    data_list = []

    items = soup.find_all('div', class_='gallery-item')
    print(f"找到 {len(items)} 个图片项")  # 调试打印

    for item in items:
        try:
            # 提取标题
            title_tag = item.find('h3', class_='gallery-title')
            title = title_tag.get_text(strip=True) if title_tag else "未知标题"

            # 提取图片
            img_tag = item.find('img', class_='gallery-image')
            if img_tag and img_tag.get('src'):
                img_src = img_tag['src']
                if not img_src.startswith('http'):
                    img_url = base_url + img_src
                else:
                    img_url = img_src
            else:
                img_url = None

            # 提取浏览量 (去除 svg 标签，只留数字)
            views_tag = item.find('span', class_='view-count')
            views_str = views_tag.get_text(strip=True) if views_tag else "0"
            views = int(views_str) if views_str.isdigit() else 0

            # 提取下载量
            downloads_tag = item.find('span', class_='download-count')
            downloads_str = downloads_tag.get_text(strip=True) if downloads_tag else "0"
            downloads = int(downloads_str) if downloads_str.isdigit() else 0

            data_list.append({
                'title': title,
                'img_url': img_url,
                'views': views,
                'downloads': downloads
            })
        except Exception as e:
            continue

    return data_list


# --- 2. 数据分析与可视化部分 (保持不变) ---

def analyze_and_visualize(data_list):
    if not data_list:
        print("没有数据可分析")
        return

    df = pd.DataFrame(data_list)

    print("--- 爬取数据前5行 ---")
    print(df.head())

    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
    plt.rcParams['axes.unicode_minus'] = False

    # 图表 1: 散点图
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=df, x='views', y='downloads', alpha=0.7, s=100)
    plt.title('PigHub: 图片浏览量与下载量分布')
    plt.xlabel('浏览量 (Views)')
    plt.ylabel('下载量 (Downloads)')
    plt.grid(True, linestyle='--', alpha=0.3)
    plt.show()

    # 图表 2: 热门 Top 10
    if len(df) > 0:
        top_10 = df.sort_values(by='downloads', ascending=False).head(10)
        plt.figure(figsize=(12, 6))
        # 使用修正后的代码，避免警告
        sns.barplot(data=top_10, x='downloads', y='title', hue='title', palette='viridis', legend=False)
        plt.title('下载量最高的 Top 10 猪猪')
        plt.xlabel('下载次数')
        plt.show()


# --- 主程序 ---
if __name__ == "__main__":
    target_url = "https://www.pighub.top/"

    # 1. 获取动态渲染后的 HTML
    html_content = fetch_dynamic_page(target_url)

    if html_content:
        # 2. 解析数据
        data = parse_html(html_content)

        # 3. 分析与画图
        if data:
            analyze_and_visualize(data)
        else:
            print("未能提取到数据，请检查解析逻辑。")