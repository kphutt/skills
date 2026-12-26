The plan put the layout pass at the end of the UI's own update step. The game runs that step before it updates its worlds. Anything a world's logic then changed on a screen missed the layout pass. It was drawn for one frame with the old layout.

The project's own words later: https://github.com/xcasadio/CasaEngineMonogame/blob/583a82b86e8ed156acbdbcf8ceeea629e95222e0/docs/decisions/0312-the-ui-is-laid-out-just-before-it-is-drawn.md

> they were drawn one frame with the layout
>   of the frame before.

Where it could be seen that day: The plan says "Unity rebuilds its UI layouts just before rendering (`Canvas.willRenderCanvases`)" yet puts the call inside the UI update. That day `CasaEngine/Framework/Application/CasaEngineGame.cs` updated the UI at lines 632 and 638, before the worlds at lines 668 and 673.
