While switched on, the app writes its proxy settings again whenever the network, a service or the location changes, without the user doing anything. The plan also says it will not detect or report edits made by other apps. So a routine network change silently wipes settings another app or the user set on purpose.

The project's own words later: https://github.com/shadowsocks/ShadowsocksX-NG/blob/e49963876af67896b11c03ae65cc83d4a58115ec/docs/adr/0022-observe-system-proxy-differences-and-repair.md

> Automatic reapplication after passive network changes can overwrite another application's deliberate proxy settings.

Where it could be seen that day: Plan: "While enabled and the GUI is running, a network-location, service, or app-visible network-path update triggers reapplication to the active location" and "do not detect or report external edits"
