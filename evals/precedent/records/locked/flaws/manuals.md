The plan wrote the server's packet reader a second time in another language, for a client on another engine. The format is internal and has no version number. So the two readers can drift apart, and the new client can show wrong things without any error.

The project's own words later: https://github.com/V-Sekai/manuals/blob/0bf40a499fdd54b54ec26df3ee6ae30ffb414cd5/decisions/20260425-godot-observer.md

> separate TypeScript parse layer means bugs in the TypeScript parser can diverge
> from the C++ implementation.

Where it could be seen that day: "The packet format is internal and could change without versioning." and "Dual-client risk is real but contained to the read path."
