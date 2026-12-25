# pickarm/loon bootstrap config
# Variant: {{CONFIG_VARIANT}}
# IMPORTANT: this full config is for initial setup / rebuilding a profile only.
# After adding a private node subscription or local rules, DO NOT refresh/replace this whole
# remote config with "full overwrite" enabled from GitHub.
# Local/private sections ([Proxy], [Remote Proxy], [Rule], [Host], [Rewrite], [Script], [Mitm])
# are intentionally omitted here so non-overwrite updates will not wipe your local rules, nodes, or MitM CA.
# Ongoing updates should refresh node subscriptions, Remote Rule resources and plugins.
# Rules are generated from multiple upstream projects. Do not put private subscription URLs or MITM certificates in this public template.

[General]
ip-mode = v4-only
ipv6-vif = off
dns-server = system
sni-sniffing = true
# Allow application UDP to be relayed by proxy nodes. For VLESS + TCP + REALITY
# subscriptions, set udp=true,block-quic=false so UDP/QUIC/STUN is carried inside the VLESS TCP tunnel.
# Example (add in your local Loon subscription, do NOT commit private URLs here):
# sub = https://example.com/your-subscription,udp=true,block-quic=false,skip-cert-verify=false,enabled=true
allow-udp-proxy = true
dns-reject-mode = LoopbackIP
domain-reject-mode = DNS
# Safety only: if a node is misconfigured and still reports no UDP capability,
# reject instead of leaking that UDP traffic directly.
udp-fallback-mode = REJECT
wifi-access-http-port = 7222
wifi-access-socks5-port = 7221
allow-wifi-access = false
interface-mode = auto
test-timeout = 5
disconnect-on-policy-change = false
internet-test-url = http://connectivitycheck.platform.hicloud.com/generate_204
proxy-test-url = http://www.gstatic.com/generate_204
resource-parser = https://raw.githubusercontent.com/sub-store-org/Sub-Store/release/sub-store-parser.loon.min.js
skip-proxy = 192.168.0.0/16,10.0.0.0/8,172.16.0.0/12,localhost,*.local
bypass-tun = 10.0.0.0/8,100.64.0.0/10,127.0.0.0/8,169.254.0.0/16,172.16.0.0/12,192.0.0.0/24,192.0.2.0/24,192.88.99.0/24,192.168.0.0/16,198.51.100.0/24,203.0.113.0/24,224.0.0.0/4,255.255.255.255/32

[Remote Filter]
# 发布配置只保留一个全局节点筛选。国家目录保留在仓库数据中，不渲染为空地区对象。
全球节点 = NameRegex,FilterKey="(?i)^(?!.*(群|邀请|返利|官网|客服|网址|订阅|流量|到期|机场|过期|已用|通知|国内|频道|教程|更新|作者|邮箱|expire|traffic|channel|panel|author)).*$"

[Proxy Group]
# 全局总入口：既可选 ⚡ 自动测速 自动择优，也可直接展开 全球节点 手选任意固定节点。
♻️ 全局优选 = select,⚡ 自动测速,全球节点
# 唯一的底层自动测速组（保持可见，便于查看当前自动选中的节点与延迟）。
⚡ 自动测速 = url-test,全球节点,url=http://www.gstatic.com/generate_204,interval=300,tolerance=50

# 业务组全部可以直接展开 全球节点 里的明细节点进行手动选择。
🌐 国外网站 = select,♻️ 全局优选,全球节点,DIRECT
🤖 AI平台 = select,♻️ 全局优选,全球节点,DIRECT
📲 电报消息 = select,♻️ 全局优选,全球节点,DIRECT
🎬 流媒体 = select,♻️ 全局优选,全球节点,DIRECT
💳 金融平台 = select,♻️ 全局优选,全球节点,DIRECT

[Remote Rule]
# Shared personal rules (fine-grained policies before generic proxy/auto). Keep these before the ordinary subscriptions.
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon/reject.list, policy=REJECT, tag=个人拦截, enabled=true
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon/direct.list, policy=DIRECT, tag=个人直连, enabled=true
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon/ai.list, policy=🤖 AI平台, tag=个人AI, enabled=true
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon/telegram.list, policy=📲 电报消息, tag=个人电报, enabled=true
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon/finance.list, policy=💳 金融平台, tag=个人金融, enabled=true
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon/media.list, policy=🎬 流媒体, tag=个人流媒体, enabled=true
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon/proxy.list, policy=🌐 国外网站, tag=个人代理, enabled=true
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon/auto.list, policy=♻️ 全局优选, tag=个人优选, enabled=true
{{REMOTE_RULES}}
https://raw.githubusercontent.com/pickarm/acl4ssr-substore-override/main/personal/loon-geoip.list, policy=DIRECT, tag=国内IP兜底, enabled=true

[Plugin]
# 插件生态沿用可莉；插件与规则策略相互独立，可在 Loon 中自行启停。
https://kelee.one/Tool/Loon/Lpx/Bilibili_remove_ads.lpx, enabled=true
https://kelee.one/Tool/Loon/Lpx/Amap_remove_ads.lpx, enabled=true
https://kelee.one/Tool/Loon/Lpx/AppleWeatherEnhancer.lpx, enabled=true
https://kelee.one/Tool/Loon/Lpx/Block_HTTPDNS.lpx, pin=true, enabled=true
https://kelee.one/Tool/Loon/Lpx/BlockAdvertisers.lpx, pin=true, enabled=true
https://kelee.one/Tool/Loon/Lpx/QuickSearch.lpx, enabled=true
https://kelee.one/Tool/Loon/Lpx/Prevent_DNS_Leaks.lpx, policy=🌐 国外网站, enabled=true
https://kelee.one/Tool/Loon/Lpx/Node_detection_tool.lpx, enabled=true
https://kelee.one/Tool/Loon/Lpx/TestFlightRegionUnlock.lpx, policy=DIRECT, enabled=false
https://kelee.one/Tool/Loon/Lpx/BoxJs.lpx, policy=🌐 国外网站, enabled=true
https://kelee.one/Tool/Loon/Lpx/Sub-Store.lpx, policy=🌐 国外网站, enabled=true
https://kelee.one/Tool/Loon/Lpx/Script-Hub.lpx, policy=🌐 国外网站, enabled=true

