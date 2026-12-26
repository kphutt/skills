The plan started the web server only after both background workers were ready, and stopped everything if any one of them ended. So a fault in background work kept the site from starting or took it down. Each extra copy of the web server also added more background workers, wanted or not.

The project's own words later: https://github.com/hexlet-basics/hexlet-basics/blob/f7abd4fa3617acb969bdd94585cfa1866e2a4016/docs/adr/0010-separate-http-and-async-processes.md

> HTTP, River workers and Watermill subscribers ran in one process, so background
> consumers affected HTTP availability and River concurrency grew with HTTP
> replicas.

Where it could be seen that day: "The first signal, startup error, runtime error, or unexpected actor completion cancels the group." and the start order "run Watermill and wait for all subscribers to become ready;" before "start HTTP."
