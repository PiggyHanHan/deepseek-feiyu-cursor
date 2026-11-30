# DeepSeek 大肥鱼 · 鼠标光标

![preview](preview.png)

把 Windows 的「正常选择」指针换成社区二创形象「鲸鱼娘 / 大肥鱼」的 Q 版小人。

- **四档尺寸** 32 / 48 / 64 / 96，Windows 按显示缩放自动挑
- **白色描边**，深色壁纸和浅色网页上都看得清
- **静态 + 动画** 两版，动画是 8 帧呼吸浮动
- **只动箭头**，文本、链接、忙碌等光标保持系统默认
- **可还原**，安装前自动备份原值

## 装上

```powershell
cd dist\DeepSeekFeiyu

pwsh -File .\install.ps1           # 装上 · 静态
pwsh -File .\install.ps1 -Anim     # 装上 · 动画
pwsh -File .\uninstall.ps1         # 还原
```

没有 pwsh 也能跑：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

也可以右键 `.ps1` →「使用 PowerShell 运行」，或者在浏览器里打开
`dist/DeepSeekFeiyu/preview.html` 先试手感——那个页面用的是真实的光标文件。

脚本写的是 `HKCU\Control Panel\Cursors` 的 `Arrow`，不需要管理员权限。

> 装完没反应的话：设置 → 辅助功能 → 鼠标指针，大小调回 `1`，样式选默认的白或黑。
> Windows 11 的彩色指针方案优先级更高，会盖掉自定义光标。

## 文件结构

```
assets/bbf/                 素材（上游原图 + 抠好的透明图）
dist/DeepSeekFeiyu/
  feiyu.cur                 静态光标，32/48/64/96
  feiyu-anim.ani            动画光标，8 帧
  install.ps1  uninstall.ps1
  preview.html              浏览器里试真光标
build.py                    打包成 CUR / ANI
prepare_asset.py            从上游图剥离透明角色
```

## 素材来源

- 素材：[Bai-Cute/big-blue-fish-desktop-pet](https://github.com/Bai-Cute/big-blue-fish-desktop-pet)（Apache-2.0）
  → `docs/images/bigbluefish-speaking-transparent.png`
- 角色动画上游：[PC2005-cloud/dsh-pet](https://github.com/PC2005-cloud/dsh-pet)（MIT）
- 角色形象：社区二创「鲸鱼娘 / 大肥鱼」——原型是 B 站创作者「上善无形」的 OC「溟月」，
  女仆装设计出自 ZipZipPipe，Q 版化出自「这个刀子真甜」。**非 DeepSeek 官方形象**。

素材一个像素都没重画，只做了裁切、抠底、描边、缩放。

## 自己重新生成

```bash
python prepare_asset.py   # 上游展示图 -> 透明角色
python build.py           # -> dist/DeepSeekFeiyu/feiyu.cur + feiyu-anim.ani
```

依赖：Python 3 + Pillow + numpy + scipy。`build.py` 会用
`user32.LoadCursorFromFileW` 自检生成的文件能否被 Windows 加载。

### 几个踩过的坑

- **别用全局阈值抠背景**。原图的白色围裙和蕾丝头饰与背景同色，一刀切会把它们一起删掉。
  正确做法是只删除「与画布边缘连通」的背景色区域。
- **ANI 里 `LIST` chunk 的长度要算上 form type**（`INFO` / `fram` 那 4 个字节），
  漏了 Windows 会拒绝加载。
- **头肩特写不适合做光标**。裁切线在 32px 下是一条硬直线，看着像半个头被切了，
  全身版轮廓反而更自然。

## License

代码 MIT，见 [LICENSE](LICENSE)。素材版权归上游作者，遵循上表各自的许可。
