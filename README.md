# 《史記》白話

一部可以在手机上从头读到尾的《史记》——一百三十篇、五十二万六千五百字原文，配逐段白话；再加一层「卷外」：一个叫司马迁的人是怎么把这本书写完的，和他留给任安的那封回信。

A single-file, fully offline *Records of the Grand Historian* reader for Android. Plain HTML + WebView, no network, no dependencies at runtime.

<table>
<tr>
<td width="33%"><img src="docs/home.jpg"></td>
<td width="33%"><img src="docs/read.jpg"></td>
<td width="33%"><img src="docs/persons.jpg"></td>
</tr>
<tr>
<td>书封 / 一百三十篇总目</td>
<td>正文：原文与白话同屏对照</td>
<td>人物：按出处聚合</td>
</tr>
<tr>
<td><img src="docs/eras.jpg"></td>
<td><img src="docs/topics.jpg"></td>
<td><img src="docs/story.jpg"></td>
</tr>
<tr>
<td>时代：十二本纪到汉武</td>
<td>专题：按主题重编篇目</td>
<td>卷外：太史公的一生</td>
</tr>
</table>

<img src="docs/poster.jpg" width="100%">

## 目录

| 路径 | 说明 |
| --- | --- |
| `史记Android/` | Android 工程（AGP 9.5.1 / compileSdk 36 / minSdk 24） |
| `史记Android/app/src/main/java/com/shiji/app/MainActivity.java` | 唯一的壳：一个 WebView + 沉浸式状态栏 + 字号锁定 |
| `史记Android/app/src/main/assets/index.html` | 合成后的单文件应用（约 8.8 MB，全部内容内联） |
| `构建源文件/app_m.html` | 移动端模板：全部样式与交互逻辑 |
| `构建源文件/build_mobile.py` | 模板 + 数据 → `index.html` 的合成脚本 |
| `构建源文件/data2.json` | 结构化正文：130 篇、篇序、段落、人物、时代、专题 |
| `构建源文件/quotes2.json` | 典故库 775 条（原句 / 释义 / 篇名 / 段号） |
| `构建源文件/biao.json` | 十表数据 |
| `docs/` | 仅用于 README 的截图 |

## 做了什么

**读**

- 一百三十篇按本纪十二、表十、书八、世家三十、列传七十分组，首页一屏看全，篇卡上带字数与已读进度。
- 正文以繁体原文为骨，每段下方紧跟白话译文，可一键切「只原文 / 原文+白话 / 只白话」。
- 段级搜索：输入简体或繁体都能命中同一段，结果直接跳到那一段并高亮。
- 阅读页底条五种布局：回顶、目录（篇内段落导航）、白话开关、排版（字号/行距/两端对齐）。

**查**

- 人物：按人名聚合其在本纪、世家、列传中的全部出处，点进去直达段落。
- 时代：十二本纪串成时间轴，从黄帝到太初。
- 专题：把散在各篇的同一主题重新编成一组（游侠、货殖、刺客、循吏……）。
- 典故：775 条成语与名句，标注出自哪一篇哪一段。

**记**

- 书签、摘录、笔记三件套；「我的」页汇总。
- 阅读进度按篇分段记录，可导出/导入 JSON 备份。

**卷外**

- 点书封进入。卷一《太史公的一生》：序幕加十四幕，从龙门出生、二十壮游、封禅之憾、李陵之祸、蚕室受刑，一直讲到「藏之名山」。解说体旁白，不用分镜口吻，每幕配一句繁体原文引句。
- 卷二《报任安书》：序加九节，逐节讲这封回信；卷末一个入口跳进整篇原文（十一节繁体全文），原文之后接白话全文。

**样子**

- 夜为墨、昼为纸两套主题，朱线（`#a03d29`）与金线（`#b8964f`）两种强调色，宋体骨架、字距放宽，正文首行缩进两字。

## 构建

前置：JDK 17、Python 3（`pip install opencc`）。

### 1. 生成 `index.html`

```bash
cd 构建源文件
python3 build_mobile.py
```

脚本会读取 `app_m.html`、`data2.json`、`quotes2.json`、`biao.json`，生成 `index_mobile.html`，并复制到 `史记Android/app/src/main/assets/index.html`。终端会打印典故条数、简体映射字数与最终体积。

### 2. 打包 APK

```bash
cd 史记Android
./gradlew assembleDebug
```

产物在 `史记Android/app/build/outputs/apk/debug/app-debug.apk`。也可以用 Android Studio 直接打开 `史记Android/`。

> 首次运行 `./gradlew` 需要联网下载 Gradle 9.9.1 发行版；此后可加 `--offline`。

## 设计取舍

- **单文件**：所有内容、样式、脚本压进一个 `index.html`，WebView 以 `file:///android_asset/` 加载。没有接口、没有缓存、没有首屏白屏，飞行模式照读。
- **繁体原文 + 简体 UI**：书名与正文保留繁体，界面文案用简体。搜索靠一张逐字 1:1 的繁→简映射表，保证字符串偏移不变，命中后能精确落回原文位置。
- **壳越薄越好**：`MainActivity` 只做四件事——沉浸式全屏、状态栏/导航栏配色、WebView 配置、`Android` 桥（返回键、Toast、进度存取）。所有排版与交互都在 HTML 里。

## 关于文本

- 《史记》原文、十表数据、《报任安书》原文均为公有领域古籍文本。
- 白话译文、篇目导读、人物与专题的编组、卷外解说文字、界面与排版设计，均为本项目原创，未经许可请勿整体转载商用。
- 引用原文时以中华点校本为参照，个别异体字与标点按电子文本习惯做了统一。

## License

代码以 MIT 许可发布，见 [LICENSE](LICENSE)。文本内容（白话译文与解说）版权另注，MIT 不覆盖。
