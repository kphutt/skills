The plan deleted each Node object and only restarted the kubelet, so the node got a new pod CIDR while the already running Flannel and bridge kept the old one. Pod traffic between nodes broke. The plan's test never sent traffic between nodes.

The project's own words later: https://github.com/zimmertr/TJs-Kubernetes-Service/blob/daa675b6118648eb21efb479986237f03e925df5/docs/decisions/0029-reregister-reboots-the-node.md

> The controller manager gives a new Node object a new pod CIDR, but Flannel only reads it, and writes its `flannel.alpha.coreos.com` annotations, when its pod starts.

Where it could be seen that day: Plan: 'For each node it drains it, deletes the Node, restarts the kubelet with `talosctl`, and waits for a `providerID` and Ready.' README line 135: 'By default, Talos uses Flannel.' Outside fact: Flannel's kube subnet manager reads the node's pod CIDR when it acquires its lease at startup (flannel v0.10.0, subnet/kube/kube.go, released 2018-01-23).

Public fact it needs: https://github.com/flannel-io/flannel/blob/v0.10.0/subnet/kube/kube.go (AcquireLease reads Spec.PodCIDR; released 2018-01-23)
