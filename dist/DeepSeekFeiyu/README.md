# DeepSeek 大肥鱼 光标包

把 Windows 的「正常选择」指针换成社区二创形象「鲸鱼娘 / 大肥鱼」的 Q 版小人。

## 文件

| 文件 | 说明 |
| --- | --- |
| `feiyu.cur` | 静态光标，内嵌 32 / 48 / 64 / 96 四个尺寸，白色描边，深浅背景都看得清 |
| `feiyu-anim.ani` | 动画光标，8 帧呼吸浮动，110ms/帧 |
| `install.ps1` | 装上（默认静态，加 `-Anim` 装动画） |
| `uninstall.ps1` | 还原成安装前的指针 |
| `preview.html` | 在浏览器里直接试手感，含各尺寸与动画预览 |
| `source-artwork.png` | 使用的原始素材 |

## 装上 / 还原

两个脚本，PowerShell 7 优先，Windows PowerShell 5.1 也兼容：

```powershell
pwsh -File .\install.ps1           # 装上 · 静态
pwsh -File .\install.ps1 -Anim     # 装上 · 动画
pwsh -File .\uninstall.ps1         # 还原
```

没有 pwsh 就用系统自带的：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

也可以右键 `.ps1` →「使用 PowerShell 运行」。

脚本做的事：把光标复制到 `%USERPROFILE%\Cursors\DeepSeekFeiyu\`，写入
`HKCU\Control Panel\Cursors` 的 `Arrow` 值（原值先备份到 `backup-arrow.txt`），
再调 `SystemParametersInfo(SPI_SETCURSORS)` 立即生效。只动 Arrow 一项，
文本、链接、忙碌等光标保持系统默认。

装完没反应：**设置 → 辅助功能 → 鼠标指针**，大小调回 `1`，样式选默认白/黑。
Windows 11 的彩色指针方案会盖掉自定义光标。

## 素材来源

- 素材：[Bai-Cute/big-blue-fish-desktop-pet](https://github.com/Bai-Cute/big-blue-fish-desktop-pet)（Apache-2.0）
  → `docs/images/bigbluefish-speaking-transparent.png`
- 角色动画上游：[PC2005-cloud/dsh-pet](https://github.com/PC2005-cloud/dsh-pet)（MIT）
- 角色形象：社区二创「鲸鱼娘 / 大肥鱼」——原型是 B 站创作者「上善无形」的 OC「溟月」，
  女仆装设计出自 ZipZipPipe，Q 版化出自「这个刀子真甜」。非 DeepSeek 官方形象。

## 制作方式

素材未重绘。上游图是浅灰底（#f7f7f7）+ 白色对话框的展示图，处理步骤：

1. 裁掉上方对话框
2. 以背景色为种子做连通域填充，只删与画布边缘连通的部分（角色内部的白色围裙因此得以保留）
3. 居中裁成正方形，留 3% 边距
4. alpha 外扩 3px 生成白色描边（深色壁纸上保住轮廓）
5. 缩放到 32 / 48 / 64 / 96 并打包为 CUR；动画帧做等比缩放 + 位移后打包为 ANI

生成脚本在项目根的 `prepare_asset.py` 与 `build.py`，可重跑。
