The plan wanted one implementation per screen, yet its second step built the chat screen's plain web version into the shared bundle. The project already had a full Angular chat component, and the pop-up window already reused it through `?embed=1`. A second bundle would keep two versions of the chat screen that drift apart. [cut: a passage]

The project's own words later: https://github.com/skycoin/skywire/blob/b2e7d67d76265881803e7ebbfac22cf6b3d8a85b/docs/design/gui-embedding-standardization.md

> skychat should **NOT** be
> rebuilt as a vanilla `mount()` bundle — it's a rich 1500-line Angular component and
> the WinBox window already reuses it via `?embed=1`; rebuilding it as a bundle would
> re-introduce the dual-surface divergence that #3641/#3596 removed.

Where it could be seen that day: Plan: "2. **skychat**: `mount()` entry for the standalone UI; Angular tab hosts it." Files that day: static/skywire-manager-src/src/app/components/pages/node/skychat/skychat.component.ts (the full Angular component) and pkg/wasmhv/browseui/browse.js lines 1584 and 1596 (the window already loads it with `?embed=1`).
