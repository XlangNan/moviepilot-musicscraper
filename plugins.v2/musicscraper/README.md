# 网易云音乐库工具箱(MoviePilot 插件)

把之前那套 Node.js 独立工具的四个功能,移植成了真正的 MoviePilot V2 插件:

- 🎵 歌单同步:免登录读取网易云 UID 下的公开歌单,匹配 Navidrome 曲库后创建播放列表
- 🖼️ 歌手头像:从 Navidrome 读取歌手列表,搜索网易云同名歌手头像并下载保存
- 💿 封面/歌词刮削:扫描音乐目录,封面嵌入音频文件、歌词存成同名 `.lrc`,支持网易云/QQ音乐/酷我音乐三个数据源
- 👀 自动监控新文件:常驻监控指定目录,新文件写入完成后自动刮削封面/歌词

## 依赖的外部服务

跟之前一样,需要额外自建两个免费的开源代理服务(不需要登录):

- [NeteaseCloudMusicApi](https://github.com/Binaryify/NeteaseCloudMusicApi) — 网易云数据源(必需)
- [Meting-API](https://github.com/metowolf/Meting-API) — QQ音乐/酷我音乐数据源(可选)

可以跟 MoviePilot 一起用 docker-compose 编排,或者独立部署,只要 MoviePilot 容器网络能访问到就行。

## 安装方式

MoviePilot 官方插件市场里没有这个插件(它不是通用需求,面向的是"自建 Navidrome + 想要中文歌曲元数据"这个
比较细分的场景),需要你自己搭一个插件市场仓库:

### 方式一:自己 fork 一个插件仓库

1. Fork [MoviePilot-Plugins](https://github.com/jxxghp/MoviePilot-Plugins) 官方仓库(或者新建一个空仓库,
   照着官方仓库的目录结构建:`plugins.v2/<插件目录>/`)
2. 把这个插件的代码放进 `plugins.v2/musicscraper/` 目录
3. 在仓库根目录的 `package.v2.json` 里加一条记录(见下面的示例)
4. 推送到你自己的 GitHub 仓库

### 方式二:直接放本地插件目录(仅本地开发测试用)

把 `musicscraper/` 整个目录复制到 MoviePilot 主程序的 `app/plugins/` 目录下,重启 MoviePilot,
设置环境变量 `PLUGIN_AUTO_RELOAD=true` 可以支持改代码自动热加载,方便调试。

### 在 MoviePilot 里启用

1. 后台 → 设置 → 插件市场,把你 fork 的仓库地址加到插件市场源里
2. 插件市场里找到"网易云音乐库工具箱",安装
3. 进入插件配置,填好网易云 API 地址、Meting API 地址(可选)、Navidrome 地址账号密码、
   音乐库根目录、是否启用自动监控

## package.v2.json 示例条目

```json
{
  "musicscraper": {
    "id": "musicscraper",
    "name": "网易云音乐库工具箱",
    "description": "歌单同步、歌手头像、封面/歌词刮削、自动监控新文件",
    "version": "1.0.0",
    "author": "xlangnan",
    "icon": "Moviepilot_A.png",
    "level": 1,
    "history": {
      "1.0.0": "首个版本"
    }
  }
}
```

## 插件页面能力说明(重要,请先看这个)

MoviePilot 插件详情页用的是声明式的 Vuetify JSON 渲染,不支持像原来 Node 版网页那样自由的自定义
JS 交互(比如实时的候选缩略图网格、拖拽勾选列表)。这个插件的详情页目前只做了:

- 自动监控状态展示
- "需要人工确认"歌曲的列表展示(只读)

**更精细的操作**(比如勾选具体要同步哪些歌单、给歌手头像逐个手动选缩略图确认、给某首歌手动搜索确认封面/歌词)
目前是通过插件 API 提供的,你可以用 Postman、curl,或者写个简单的浏览器脚本/书签工具去调用这些接口。
下面是接口列表(都需要 MoviePilot 的 API 鉴权 token,具体获取方式见 MoviePilot 自己的 API 文档):

| 接口 | 方法 | 说明 |
|---|---|---|
| `/api/v1/plugin/MusicScraper/playlists` | GET | 获取网易云歌单列表 |
| `/api/v1/plugin/MusicScraper/sync_playlists` | POST | 同步选中的歌单,body: `{playlist_ids: [...], dry_run: bool}` |
| `/api/v1/plugin/MusicScraper/artists` | GET | 获取 Navidrome 歌手列表 |
| `/api/v1/plugin/MusicScraper/artist_search` | GET | 搜索网易云歌手头像候选,参数 `name` |
| `/api/v1/plugin/MusicScraper/artist_image_save` | POST | 保存歌手头像,body: `{artist_name, image_url}` |
| `/api/v1/plugin/MusicScraper/song_search` | GET | 搜索歌曲,参数 `source`(netease/tencent/kuwo)、`keyword` |
| `/api/v1/plugin/MusicScraper/scrape_song` | POST | 给某首歌应用封面/歌词,body: `{path, candidate, cover, lyrics}` |
| `/api/v1/plugin/MusicScraper/scan` | POST | 扫描目录批量刮削,body: `{sub_dir, cover, lyrics, overwrite}` |
| `/api/v1/plugin/MusicScraper/watch_status` | GET | 查询自动监控状态 |

如果后续想要更好的交互体验,可以考虂升级成 Vue 联邦组件模式(需要单独的前端构建流程),
或者干脆继续用之前那套独立的 Node.js 网页工具做精细操作、MoviePilot 插件只负责"自动监控 + 后台跑批"这部分。

## 已验证的功能点

开发过程中在沙箱环境用真实的 mp3/flac/m4a/ogg 文件 + 模拟的网易云/Navidrome 接口做过端到端测试,
确认以下路径都能正常工作:

- 四种音频格式的标签读取、封面嵌入(字节级校验)、歌词文件写入
- 目录递归扫描 + 批量刮削(含精确匹配自动处理、模糊/无匹配归入待确认列表)
- 去抖动的文件监控(等文件真正写完再处理,不会处理到拷贝一半的文件,含递归子目录检测)
- 歌单同步的匹配与创建播放列表(表单编码修复过 414 问题)
- 歌手头像搜索与保存

**没有在真实 MoviePilot 环境里跑过**,`_PluginBase` 的具体行为(数据持久化、API 鉴权、
Vuetify JSON 渲染的实际显示效果)以文档为准,如果装上之后 UI 显示不对或者跑不起来,
把报错发给我,照着实际情况调。

## 已知限制

- 跟之前 Node 版一样:简繁体转换未处理、同名不同版本可能匹配错、QQ音乐酷我音乐依赖第三方逆向接口稳定性
- 插件页面的交互能力受 Vuetify JSON 声明式渲染限制,复杂操作需要走 API 调用
