The plan held SkiaSharp at the lowest version because a higher one would break restore for Uno apps. But Uno lets each project set that version itself with a property, and the plan names the sister property for Svg.Skia. [cut: a passage] The low floor also kept out libraries that need a newer SkiaSharp, and the plan itself already lists one such library.

The project's own words later: https://github.com/Mapsui/Mapsui/blob/946edca85e4ab08e9f3e23d87ff5723dcd56ddc9/docs/decisions/0003-latest-skiasharp-and-dependencies.md

> But the Uno.Sdk lets a project override those pins with the `SkiaSharpVersion`, `HarfBuzzSharpVersion` and `SvgSkiaVersion` properties.

Where it could be seen that day: Plan: "A higher floor makes Uno apps on that SDK fail restore with a package downgrade error." The same plan says apps "must raise it with `SvgSkiaVersion`" and "every 0.6 release requires SkiaSharp 4.153.1". Outside fact: Uno's docs page using-the-uno-sdk.md lists `SkiaSharpVersion` among the supported version properties (page as of 2026-05-02).

Public fact it needs: https://github.com/unoplatform/uno/blob/39a56978e16b2fabaa2e355a21bfe9c05eb24322/doc/articles/features/using-the-uno-sdk.md (2026-05-02)
