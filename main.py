import requests
import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px


# paste your cURL script here(include the request line)

# end here


def downimage(url,file_name):
    folder_path=os.path.dirname(file_name)
    if folder_path and not os.path.exists(folder_path):
        os.makedirs(folder_path)
        print(f"已自动创建文件夹{folder_path}")
    if os.path.exists(file_name):
        print(f"File already exist：{file_name}")
        return
    try:
        # 发送 GET 请求
        response = requests.get(url, stream=True)
        # 检查请求是否成功 (状态码 200)
        response.raise_for_status()

        # 以二进制写入模式打开文件
        with open(file_name, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)
        print(f"Download as: {file_name}")

    except requests.exceptions.RequestException as e:
        print(f"Download failed: {e}")


# print(response.json())
jsonname="pighub_data.json"
with open(jsonname, 'w', encoding='utf-8') as f:
    json.dump(response.json(), f, ensure_ascii=False, indent=4)
print(f"Save json file {jsonname}")
print(f"Total {response.json()['total']}")
df=pd.DataFrame(response.json()['images'])
df["view_count"]=pd.to_numeric(df["view_count"],errors='coerce').fillna(0)
df["download_count"]=pd.to_numeric(df["download_count"],errors='coerce').fillna(0)
# print("\n--- 数据预览 ---")
# print(df[['title', 'view_count', 'download_count']].head())
plt.rcParams['font.sans-serif'] = [
    'Microsoft YaHei',     # 优先使用微软雅黑 (Win)
    'Hei',                 # Mac 的中文黑体
    'Arial Unicode MS',    # Mac 备选
    'Segoe UI Emoji',      # Emoji 备选
    'SimHei'               # 最后才用 SimHei
]
plt.rcParams['axes.unicode_minus'] = False

plt.figure(figsize=(10,6))
sns.scatterplot(data=df,x='view_count',y='download_count',alpha=0.6)
plt.title("浏览量和下载量的关系（基于 API 数据）")
plt.xlabel("浏览量")
plt.ylabel("下载量")
plt.show()

# top10=df.sort_values("download_count",ascending=False).head(10)
# plt.figure(figsize=(12,6))
# sns.barplot(data=top10,x='download_count',y='title',hue='title',palette='viridis', legend=False)
# plt.title("下载量 Top 10")
# plt.show()

top_15 = df.sort_values(by='download_count', ascending=False).head(15)

# 5. 画图 (使用 Plotly)
print("正在生成图表，将会自动打开浏览器...")

fig = px.bar(top_15,
             y='title',              # Y轴放标题（包含Emoji）
             x='download_count',     # X轴放数值
             orientation='h',        # 水平柱状图
             title='PigHub 热门猪猪排行榜 🐖',
             text='download_count',  # 在柱子旁显示具体数字
             color='download_count', # 颜色随数值变化
             color_continuous_scale='Viridis') # 配色方案

# 6. 调整布局（关键：让Y轴按数值排序，而不是按名字排序）
fig.update_layout(
    yaxis={'categoryorder':'total ascending'},
    font=dict(size=14),  # 调整整体字体大小
    height=800           # 图表高度
)

# 7. 显示
fig.show()
print("正在将猪猪表情包下载到本地：")
for image in response.json()['images']:
    downimage(url="https://www.pighub.top/"+image['thumbnail'], file_name="down/"+image['filename'])
print("下载完毕，如果出现下载错误建议重新运行程序，会自动跳过已经下载的表情。")