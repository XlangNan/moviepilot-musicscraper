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

## 插件界面说明

这个插件用的是 **Vue 联邦组件模式**(不是简单的 Vuetify JSON 表单),侧栏会出现一个独立的
"网易云音乐库工具箱"全页入口,四个功能都做了完整的交互界面,不需要再手动调 API:

- **歌单同步**:加载歌单列表 → 勾选 → 预览/正式同步
- **歌手头像**:加载歌手列表 → 按名字过滤/只看未保存 → 点"搜索头像"看候选缩略图 → 点选保存
- **封面/歌词刮削**:填扫描目录和选项 → 一键批量扫描;也有单曲手动搜索(填文件绝对路径 + 关键词,
  三个数据源可选)直接确认应用
- **自动监控**:查看当前监控状态和已处理数量

后端的 9 个 API 接口(`get_api()` 里定义的那些)还在,前端组件内部就是通过它们跟后端交互的,
如果你想自己写脚本调用也完全可以,接口没有变。

### 前端源码在哪、怎么改

`frontend-src/` 目录下是完整的 Vue 3 + Vite + TypeScript 源码,`dist/assets/` 下是已经编译好的产物
(MoviePilot 直接加载这个,不需要你自己构建就能用)。如果想改界面:

```bash
cd frontend-src
npm install
npm run build       # 等效于 vue-tsc -b && vite build,会同时做类型检查和构建
```

构建完成后,把 `frontend-src/dist/assets/` 下面**除了这两样东西之外的所有文件**复制到插件的 `dist/assets/` 目录覆盖:
- `__federation_shared_vuetify/` 整个文件夹(MoviePilot 主程序自己已经提供了 Vuetify,不需要重复打包)
- `index-*.js`(这个是本地开发预览用的入口文件,插件运行时用不上)

其余所有文件(包括看起来命名不太规律的 `_virtual___federation_fn_import-*.js`,这个是联邦组件运行时真正依赖的文件,
即使官方文档说只需要 `__federation_*` 命名的文件,实测下来这个也必须带上,不然组件会因为缺依赖加载失败)都要复制过去。

改完 Python 后端代码不需要重启前端构建,改完 Vue 组件也不需要重启 MoviePilot 后端,两边是分开的。

## 已验证的功能点

开发过程中在沙箱环境用真实的 mp3/flac/m4a/ogg 文件 + 模拟的网易云/Navidrome 接口做过端到端测试,
确认以下路径都能正常工作:

- 四种音频格式的标签读取、封面嵌入(字节级校验)、歌词文件写入
- 目录递归扫描 + 批量刮削(含精确匹配自动处理、模糊/无匹配归入待确认列表)
- 去抖动的文件监控(等文件真正写完再处理,不会处理到拷贝一半的文件,含递归子目录检测)
- 歌单同步的匹配与创建播放列表(表单编码修复过 414 问题)
- 歌手头像搜索与保存

前端部分:
- `frontend-src` 用官方推荐的完整构建命令(`vue-tsc -b && vite build`)跑通,类型检查和构建都无报错
- 检查过编译产物的内部依赖引用,确认 `Config`/`AppPage` 两个联邦组件用到的所有文件都完整存在、
  没有缺失的依赖(这一点上跟官方文档写的"只需要 `__federation_*` 命名文件"有出入,实测发现还需要
  额外带上一个 `_virtual___federation_fn_import-*.js`,已经在打包时处理好了)

**没有在真实 MoviePilot 环境里跑过**——`_PluginBase` 具体行为(数据持久化、API 鉴权)、
以及最关键的**联邦组件在真实 MoviePilot 前端里能不能正常渲染、`props.api` 的调用方式对不对**,
都是严格按官方文档写的,但没有实机验证过。如果装上之后界面显示不出来、点按钮没反应,
把浏览器控制台(F12 → Console/Network)的报错发给我,照着实际情况调——大概率是 `props.api`
的调用签名(比如是否需要额外的 `{params: ...}` 包装)跟我猜测的不完全一致,这种问题改起来很快。

## 已知限制

- 跟之前 Node 版一样:简繁体转换未处理、同名不同版本可能匹配错、QQ音乐酷我音乐依赖第三方逆向接口稳定性
- 插件页面的交互能力受 Vuetify JSON 声明式渲染限制,复杂操作需要走 API 调用
