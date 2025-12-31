一个爬取 https://www.pighub.top/ 的图片并可视化的简易 python 脚本。

# 本地开发 (Local Development)

### 1. 克隆项目

```
git clone git@github.com:shmilyty/pig-crawler.git
cd pig-crawler
```

#### 2. 安装依赖

```bash
pip install requests pandas matplotlib seaborn plotly
```

### 3. 配置访问请求

在 https://www.pighub.top/all 打开开发人员工具的 Network 页面，刷新原网页会出现一个叫 `all-image` 的 fetch，右击后面形如 `all.js?v=...` 的部分，选择 复制-以 cUrl(Bash) 形式复制。

将复制的内容粘贴到 https://curlconverter.com/ ，会生成一个 Python 代码，形如下面这样：

```python
cookies = {
    'cf_clearance': '一串字符'
}

headers = {
    'accept': '*/*',
    'accept-language': 'zh-GB,zh;q=0.9,en-CN;q=0.8,en;q=0.7,zh-CN;q=0.6',
    'priority': 'u=1, i',
    'referer': 'https://www.pighub.top/all',
    'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
}


response = requests.get('https://www.pighub.top/api/all-images', cookies=cookies, headers=headers)
```

这串代码复制粘贴到 `main.py` 的开头去，即可运行。