The plan marks a catalog's target OpenShift version by the tag of its parent image. An image has one such parent, so a team that supports several OpenShift versions must keep and build a separate copy for each one, even when the contents are the same. [cut: a passage]

The project's own words later: https://github.com/konflux-ci/architecture/blob/4e02885adb5ff83f7111794ef64a28718fddd2f6/ADR/0074-fbc-ocp-version-label-and-binaryless-support.md

> Under ADR 26, product teams must produce one FBC fragment per OCP version they intend to target,

Where it could be seen that day: All FBC components intending to be released to OCP will be built using a OCP-specific parent image containing the target version number as a tag.
