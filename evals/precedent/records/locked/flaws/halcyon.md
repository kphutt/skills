The plan kept the old basic physics engine as a second engine, partly for regions that want no physics. The code already had a region setting that turns physics off while the real engine runs. [cut: a passage]

The project's own words later: https://github.com/HalcyonGrid/halcyon/blob/a3b70f3870c6fc60a1e613043b0d12dbde7b901c/docs/physics/adr/0003-jolt-is-the-only-physics-engine.md

> A region that wants physics off already has `RegionSettings.DisablePhysics`, which estate tools set at run time (`EstateManagementModule.cs`), with the scene still running on the real engine.

Where it could be seen that day: Plan: "(the first being basic physics, which stays for tests and for regions that want no physics)". Files that day: OpenSim/Framework/RegionSettings.cs line 168 (`public bool DisablePhysics`) and OpenSim/Region/CoreModules/World/Estate/EstateManagementModule.cs lines 668 to 670.
