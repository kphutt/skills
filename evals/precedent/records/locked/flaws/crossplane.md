A resource claim is meant to be portable, so an app developer need not know which cloud provider sits behind it. But a claim that picks a class must name it by its exact provider-specific kind and version, so that claim works with one provider only. The only portable route left is a single default class per namespace. A team cannot offer several generic classes of service by name.

The project's own words later: https://github.com/crossplane/crossplane/blob/4c7e56e0894f2d669ee011da02629de130e33224/design/defunct/one-pager-default-resource-class.md

> strongly-typed resource classes introduce a reduction in portability of resource

Where it could be seen that day: This model is powerful because it allows an application developer to create a resource claim without having to know the implementation details or even the underlying provider.
