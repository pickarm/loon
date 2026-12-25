# Loon Rules

## 跨设备个人规则

网页管理：**https://pickarm.github.io/acl4ssr-substore-override/**。个人规则统一保存在 `pickarm/acl4ssr-substore-override` 的 `personal/rules.json`，本仓库不再另复制一份个人数据。

新 bootstrap 模板在普通远程规则之前引用个人直连、代理、AI、拦截规则；普通规则之后用远程 `personal/loon-geoip.list` 做国内 IP 兜底，不再在本地 `[Rule]` 提前放 GEOIP,CN,DIRECT。

**已有设备请一次性手动迁移，不要覆盖主配置：**

1. 打开管理网页的“设备接入”，复制 Loon 接入片段。
2. 把新版片段中的 8 条个人订阅合并到本地 `[Remote Rule]` 最前面；如果已接入旧版 4 条个人订阅，请替换它们。普通订阅保留。
3. 如果 `[Rule]` 原来有 `GEOIP,CN,DIRECT`，为让个人 IP 规则也能覆盖它，请移除该行，并在 `[Remote Rule]` 最末尾加入：

```ini
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon-geoip.list, policy=DIRECT, tag=国内IP兜底, enabled=true
```

4. 保留已有节点订阅、策略组、证书，刷新远程规则即可。

网页编辑保存后再刷新各设备规则；不要更新整份公共 bootstrap。个人订阅地址使用 Raw，避免 CDN 缓存延迟；Raw 不通时自行使用可访问镜像。Loon 的本地规则、插件规则仍可能优先于远程订阅，存在冲突时要调整对应本地规则或插件。

网页分类与客户端分组分开维护：例如 YouTube 在 Clash 对应油管组，在 Loon 对应流媒体组；微软在 Clash 对应微软服务组，在 Loon 默认 DIRECT。每条规则也可单独覆盖各端映射。Loon 保留原 6 个可见策略组，不会为了适配 Clash 新增地区组。规则输出地址为 `personal/loon/{分组ID}.list`。

面向中国大陆网络环境的 **Loon 配置 + 多源聚合规则库**。规则数据来自多个成熟上游，经统一解析、去重、CN Guard 与语义测试后发布到 `release` 分支。

当前生成 **61 个细粒度规则集**。规则可以继续增加，但 Loon 用户可见策略保持精简：**规则细、组少、业务组里直接选具体节点**。

## 🚀 首次安装 / 重建配置

下面三个地址是 **bootstrap 模板**，用于第一次建立 Loon 配置，或者需要重建整个 profile 时使用；它们不再作为日常“整份配置更新”入口。

| 版本 | 首次安装场景 | 配置地址 |
|---|---|---|
| 🌐 **Loon.conf** | 推荐，直连 GitHub Raw（无 CDN 缓存） | `https://raw.githubusercontent.com/pickarm/loon/release/config/Loon.conf` |
| 🇨🇳 **Loon-CN.conf** | 兼容旧链接（已切换为直连 GitHub Raw，无缓存） | `https://raw.githubusercontent.com/pickarm/loon/release/config/Loon-CN.conf` |
| 🚀 **Loon-Proxy.conf** | 兼容旧链接（已切换为直连 GitHub Raw，无缓存） | `https://raw.githubusercontent.com/pickarm/loon/release/config/Loon-Proxy.conf` |

三个发布配置均已移除 jsDelivr 与第三方镜像缓存，全部规则及 Sub-Store parser 统一直连 `raw.githubusercontent.com`。

> 公共模板永远不会保存私人订阅 URL、MITM CA、证书或密码。首次导入后，请在 Loon 本地添加自己的节点订阅。

## 🔒 安全更新：不再覆盖本地规则与私人节点

公共模板与发布配置已**刻意省略** `[Proxy]`、`[Remote Proxy]`、`[Rule]`、`[Host]`、`[Rewrite]`、`[Script]`、`[Mitm]` 等全部本地/私人段落（仅保留 `[General]`、`[Remote Filter]`、`[Proxy Group]`、`[Remote Rule]`、`[Plugin]` 这 5 个公共骨架段落），避免你在 Loon 中执行非全覆盖更新时，把本地规则、私人节点订阅或 MitM 证书覆盖为空。

以后按两层使用：

```text
本地私人区（公共配置完全不触碰，切记关闭“全覆盖更新”）
├── [Proxy] / [Remote Proxy] ← 你的节点与私人订阅
├── [Rule]                   ← 你的本地规则（长期规则更建议放 Rule Desk 网页或独立本地插件）
└── [Host] / [Rewrite] / [Script] / [Mitm] ← 你的本地重写与证书

公共骨架与远程资源
├── [General] / [Remote Filter] / [Proxy Group]
├── [Remote Rule]            ← 直连 GitHub Raw 的 release/rules/*
└── [Plugin]                 ← 各插件自己的远程资源
```

**日常更新时只刷新：节点订阅、Remote Rule、Plugin；如确需更新公共配置，切勿勾选 Loon 的“全覆盖更新”（整文件替换仍会清空未包含的本地内容）。**

规则内容本来就是通过 `[Remote Rule]` 引用 `release/rules/*`，所以仓库每日更新规则时，不需要替换主配置。长期个人规则建议写入跨设备个人规则网页（Rule Desk）或独立本地插件，即使重装或误开全覆盖也不会丢失。

如果以后本仓库修改的是 `[General]`、`[Proxy Group]` 这类“主配置结构”，README 会明确标成需要手动迁移/重建；这种结构升级不会伪装成普通规则更新。

## VLESS UDP-over-TCP

这套配置按 **VLESS + TCP + REALITY / Vision** 节点设计。应用产生的 UDP 不会被全局禁掉，而是由 Loon 交给 VLESS 节点转发：

```text
应用 UDP（语音 / STUN / QUIC / 游戏）
        ↓
Loon UDP 代理
        ↓
VLESS UDP relay
        ↓
VLESS 的 TCP + REALITY 连接
        ↓
VPS
        ↓
目标 UDP
```

`[General]` 开启：

```ini
allow-udp-proxy = true
```

并且不再配置 `disable-stun` 或 `disable-udp-ports`。为了避免订阅里的 VLESS 节点默认 `udp=false`，添加 `[Remote Proxy]` 订阅时应使用：

```ini
udp=true,block-quic=false
```

`udp-fallback-mode = REJECT` 只作为误配置保护：如果某个节点最终仍然报告“不支持 UDP”，就拒绝该流量而不是绕过代理直连。它不会阻断已经启用 UDP relay 的 VLESS 节点。

VPS 不需要开放额外 UDP **入站**端口；VLESS 外层仍走 TCP。服务端需要能够正常向互联网发起 UDP **出站**连接。

## 策略结构

### 1. 发布配置只保留 7 个可见策略组

```text
♻️ 全局优选
⚡ 自动测速
🌐 国外网站
🤖 AI平台
📲 电报消息
🎬 流媒体
💳 金融平台
```

不再显示：

```text
香港手动策略 / 香港时延优选
台湾手动策略 / 台湾时延优选
日本手动策略 / 日本时延优选
……
兜底后备策略
微软服务
苹果服务
游戏平台
YouTube / Netflix / 国外媒体的独立策略组
```

其中 YouTube、Netflix 和其他国外媒体统一进入 `🎬 流媒体`；Microsoft、Apple、游戏规则默认直接 `DIRECT`，因此不再占用可见策略卡片。

### 2. 每个需要代理的业务组都可以直接手选明细节点

所有代理业务组都引用同一个 `全球节点` Remote Filter：

```text
🤖 AI平台
├── ♻️ 全局优选
├── 实际节点 A
├── 实际节点 B
├── 实际节点 C
└── DIRECT
```

`🌐 国外网站 / 📲 电报消息 / 🎬 流媒体 / 💳 金融平台` 同样如此。

### 3. 全局总控二合一 + 唯一自动测速组

```text
♻️ 全局优选 = select,⚡ 自动测速,全球节点
⚡ 自动测速 = url-test,全球节点,url=http://www.gstatic.com/generate_204,interval=300,tolerance=50
```

在 `♻️ 全局优选` 中选 `⚡ 自动测速` 即为自动测速择优，直接点选下面的具体节点即可让所有跟随它的业务组一起手动切换。`⚡ 自动测速` 保持可见，方便查看当前自动选中的节点和延迟。不会再生成任何国家/地区专属 `url-test`，所以不会出现没有节点却显示 `N/A / Failed` 的国家策略组。

### 4. 国家目录保留，但不渲染到 Loon

仓库仍保留 `sources/countries.json`，包含完整 ISO 3166-1 国家/地区目录与常用中文/城市别名，便于以后做节点分类或订阅预处理。

**发布到 Loon 的配置不会把这些国家逐个生成 Remote Filter。**

最终 `[Remote Filter]` 只有：

```text
全球节点
```

因此某个国家没有节点时，配置里根本没有对应的国家对象，也就不会显示空组。

## 规则映射

| 规则类型 | 输出策略 |
|---|---|
| OpenAI / Claude / Gemini / Copilot / AI | `🤖 AI平台` |
| Telegram | `📲 电报消息` |
| YouTube / Netflix / Disney / Spotify / TikTok / Twitch / Prime Video / HBO / Hulu / Bahamut / Emby | `🎬 流媒体` |
| PayPal / Binance / OKX | `💳 金融平台` |
| Microsoft / Bing / OneDrive / Apple / 游戏平台 | `DIRECT` |
| 其他海外社交 / GitHub / GitLab / Docker / Cloudflare / Google / Dropbox / Speedtest / Global Proxy | `🌐 国外网站` |
| 国内 App / China / LAN / Download / PT / SteamCN / BiliBili | `DIRECT` |

发布配置不再写入显式 `FINAL` 规则。只有命中现有本地/远程规则的流量才会被这些策略映射处理。

## 共享 CDN 保护（减少过度代理）

`sources/shared_cdn_roots.json` 列出了 CloudFront、Akamai、Fastly、Azure CDN、jsDelivr、Cloudflare 等可能由大量不同网站共同使用的 CDN / 平台域名。

构建 `🌐 国外网站` 的 **Blacklist / Fallback** 两个通用规则包时，自动删除这些根域名的整站 `DOMAIN-SUFFIX` 规则（例如 `DOMAIN-SUFFIX,cloudfront.net`），避免单个共享 CDN 根域名就把全部客户流量强行代理。

**注意：这不是 CDN 直连白名单。** 以下行为保持不变：

- 更精确的单个 CDN 子域名仍按原规则处理，比如 `DOMAIN,d123.cloudfront.net`。
- AI / 流媒体等专用规则包不受这个保护器裁剪；ChatGPT 动态 Azure 后端的复合规则照常保留。
- 只有确认在自己网络中可直连的具体 CDN 域名，才应手动加入 `override/direct.list`；它们会优先匹配 DIRECT，并参与 CN Guard。
- 如果确实想让某个共享 CDN 根域名整站走代理，可以**显式**在 `override/proxy.list` 写对应 `DOMAIN-SUFFIX`，覆盖上述保护器。

单纯被保护器去掉宽泛规则，并不保证该 CDN 会直连或一定连通；最终仍受其他更精确规则和客户端默认行为影响。

CI 运行 `tests/test_shared_cdn_guard.py`，并在生成阶段检查通用 CDN 根域名没有意外重新进入 Blacklist / Fallback。

这次更新只涉及已配置的 Remote Rule 远程内容；**刷新规则资源即可，不要重新导入整份 `Loon-CN.conf`**，否则可能覆盖本地私人节点订阅。

## iOS Gemini 分流补充

为解决 Gemini App 在规则模式下漏到普通海外策略或直连的问题，`override/gemini.list` 固定 10 个**精确主机规则**（其中 `gemini.google.com` 之前已收录）。覆盖 `jnn-pa.googleapis.com`、`waa-pa.clients6.google.com`、`ogads-pa.clients6.google.com`、`optimizationguide-pa.googleapis.com`、`www.googleapis.com`、`ogs.google.com`，以及 `ssl.gstatic.com`、`fonts.googleapis.com`、`www.gstatic.com` 等静态资源。

这些域名来自 [Google 官方 Gemini App 防火墙主机清单](https://knowledge.workspace.google.com/admin/generative-ai/gemini-app/gemini-app-firewall-settings)。生成器在 CN Guard 之后将 Gemini 特定覆盖注入细粒度 `AI/Gemini.list` 和发布版 `Bundles/AI.list`；`🤖 AI平台` 的 Remote Rule 位于 `DIRECT` 规则包之前。这样不会被既有的静态资源直连规则提前截获。

**不会把整个 `google.com`、`googleapis.com`、`gstatic.com`、`youtube.com` 改成 AI 策略**，避免影响其他 Google 服务。反过来，共用精确主机如 `www.gstatic.com` 和 `fonts.googleapis.com` 在这些域名上的**其他应用流量**也会被导入 AI，这属于按域名分流的边界，无法只根据域名识别来源是否是 Gemini App。

**升级方式：只刷新 Loon 的「🤖 AI平台」Remote Rule**（建议已迁移为直连 GitHub Raw 地址以避免缓存延迟）。**不要重新导入整份 `Loon-CN.conf`**，否则可能再次覆盖私人节点订阅。Loon 日志若显示更早的本地规则/插件命中，需单独排查优先级。

## iOS Muse 分流补充

为避免 Meta Muse iOS 客户端与云端虚拟机连接分离或部分域名漏命中，`override/muse.list` 收录了 Muse 核心域名、云端虚拟机后缀（`muse.ai`、`museai.com`、`metaaivm.com`、`meta.ai`、`ecto1.ai`、`ecto1usercontent.com` 等）以及鉴权、Graph API、实时语音与 OHTTP 隐私中继端点（`auth.meta.com`、`meta.graph.meta.com`、`meta-ohttp-config-prod.fastly-edge.com`、`meta-ohttp-relay-prod.fastly-edge.com`、`meta.privacy-gateway.cloudflare.com`、`meta.hpke-keys.privacy-gateway.cloudflare.com`、`ohttp-gateway.atmeta.com` 等 16 个精确主机）。

生成器在 CN Guard 之后将 Muse 覆盖注入细粒度 `AI/AI.list` 和发布版 `Bundles/AI.list`，使相关请求统一归入 `🤖 AI平台`；同时不把 `facebook.com`、`fbcdn.net`、`meta.com`、`cloudflare.com`、`fastly-edge.com` 等宽泛根域整站改走 AI 策略，以免影响其他普通业务。

**升级方式：只刷新 Loon 的远程规则资源（不要重新导入整份 `Loon-CN.conf`）**，并在 `🤖 AI平台` 策略组选中 Muse 官方支持地区的稳定节点。

## 广告规则

**不生成独立广告规则集，也没有广告拦截策略组。**

Ads / REJECT 会在构建目录阶段排除。Loon 插件区与规则系统相互独立，插件可自行启停。

## 当前规则目录

```text
rules/
├── AI/
├── Social/
├── Streaming/
├── Developer/
├── Storage/
├── Vendor/
├── Finance/
├── Game/
├── Download/
├── Utility/
├── ChinaApp/
├── China/
├── Proxy/
└── Basic/
```

## 数据源

主要使用：

- `blackmatrix7/ios_rule_script`
- `fmz200/wool_scripts`
- `Loyalsoldier/surge-rules`
- `felixonmars/dnsmasq-china-list`
- 可莉 Loon 插件资源

基础目录在 `sources/sources.json`，增量目录放在 `sources/extensions/*.json`。构建前 `scripts/prepare_catalog.py` 会合并扩展规则、排除 Ads / REJECT、清理不再使用的上游，并保证细规则优先于 China / Global 宽泛规则。

## CN Guard

国内直连规则和 `cn_protect` 规则形成保护集合。海外规则发布前与该集合做冲突过滤，尽量避免国内域名误送入代理策略。

## 自动化

- Pull Request：真实拉取上游并完整 Validate，不发布。
- main / 定时任务：校验通过后更新 `release`。
- 每天北京时间 02:23 自动更新。
- 大规则集异常骤降会阻止发布。
- 关键域名有语义测试。
- `AND / OR / NOT` 逻辑规则会原样保留；发现未知规则类型时构建直接失败，不再静默丢规则。
- ChatGPT 的 Azure WebPubSub / Azure Front Door 动态后端规则有独立语义校验。
- 发布配置强制只能存在 7 个可见策略组（全局总控 `♻️ 全局优选` + 唯一测速组 `⚡ 自动测速` + 5 个业务组）、1 个 `url-test` 和 1 个 `全球节点` Remote Filter，并禁止显式 `FINAL`；任何地区手动/地区时延策略或空国家 Filter 都会让构建失败。
- 构建阶段自动清洗 Loon 3.5.5+ 不兼容语法：跳过上游 `RULE-SET` 引用、将误标为 `IP-CIDR` 的 IPv6 网段自动纠正为 `IP-CIDR6` 并规整为标准网络地址（去除主机位，`strict=True` 校验）、校验 `IP-ASN` 必须为纯数字、仅在 `URL-REGEX` / `USER-AGENT` 值包含英文逗号或首尾空白时包裹双引号（避免无谓加引号）、规范化 `AND / OR / NOT` 逻辑规则内引号外多余空格；同时除 `China/ChinaIP.list` 外，其余规则集的 `IP-CIDR / IP-CIDR6 / IP-ASN` 均强制追加 `no-resolve`。
- 个人规则按“精确优先于宽泛”排序（`reject → direct → ai → telegram → finance → media → proxy → auto`），防止通用 `个人代理` 规则抢走精细分组流量；所有发布配置已彻底移除 jsDelivr 与第三方镜像缓存，统一直连 `raw.githubusercontent.com`。
- `Bundles/ChinaIP.list`（`🇨🇳 中国IP`）已从 `Bundles/Direct.list` 拆分出来，固定排在 `Bundles/Blacklist.list` 与 `Bundles/Fallback.list` 之后（位于 `personal/loon-geoip.list` 之前），避免在到达代理规则前触发本地 DNS 解析。
- 流媒体规则统一合并为单个 `Bundles/Streaming.list`；旧地址 `Bundles/YouTube.list` 与 `Bundles/Netflix.list` 保留为占位文件（仅含 `DOMAIN,deprecated-merged-into-streaming.invalid`），防止存量设备在手动清理前遇到 HTTP 404。
- 公共配置模板与发布配置必须省略 `[Proxy]`、`[Remote Proxy]`、`[Rule]`、`[Host]`、`[Rewrite]`、`[Script]`、`[Mitm]` 等全部本地/私人段落（仅保留 `[General]`、`[Remote Filter]`、`[Proxy Group]`、`[Remote Rule]`、`[Plugin]`）；CI 会拒绝任何重新引入上述本地段落或真实订阅 URL 的提交。
- 发布配置必须携带“bootstrap only”安全提示，防止把整份远程配置当作日常更新资源。

## Loon 3.5.5+ 规则兼容与安全迁移

已有设备升级 Loon 3.5.5+ 后，**不要重新导入整份 `Loon-CN.conf`**，按以下方式原地更新即可保留私人节点订阅：

1. 将 `[Remote Rule]` 中原有的 `cdn.jsdelivr.net` 或 `githubproxy.cc` 地址统一替换为直连 GitHub Raw（`https://raw.githubusercontent.com/pickarm/loon/release/rules/Bundles/...`），彻底规避 CDN 缓存；个人规则按精确优先排序（`reject → direct → ai → telegram → finance → media → proxy → auto`）。
2. 若当前规则模式下无法拉取远程规则，可先临时切到**全局代理**模式，再在 **配置 → 规则（远程规则）** 执行全部刷新。
3. 在 `[Remote Rule]` 中移除已合并的 `Bundles/YouTube.list` 与 `Bundles/Netflix.list` 两条旧订阅（未移除前也不会 404，仅保留占位），仅保留 `Bundles/Streaming.list`。
4. 在 `Bundles/Fallback.list` 之后、`personal/loon-geoip.list` 之前新增 `Bundles/ChinaIP.list`：

```ini
https://raw.githubusercontent.com/pickarm/loon/release/rules/Bundles/ChinaIP.list, policy=DIRECT, tag=🇨🇳 中国IP, enabled=true
```

## 手工纠错

- `override/direct.list`：强制直连，并进入 CN Guard 保护集合。
- `override/proxy.list`：强制代理，在 CN Guard 完成后追加到 Global Proxy。

格式使用 Loon 标准规则：

```text
DOMAIN-SUFFIX,example.com
DOMAIN,api.example.com
IP-CIDR,1.2.3.0/24,no-resolve
```

## 本地构建

需要 Python 3.10+ 和 Git：

```bash
python scripts/prepare_catalog.py
python scripts/build.py --refresh
```

生成内容位于 `rules/`、`config/` 和 `build/report.json`。

生成规则仍受各上游项目自身许可与版权约束。本仓库不会把用户私人订阅、证书或口令写入公共文件。
