The Pods directory was committed so that Carthage could build the framework. That made the framework statically embed Contentful, AlamofireImage and Alamofire from Pods, while Carthage users also ship their own copies of the same libraries.

The project's own words later: https://github.com/contentful/rich-text-renderer.swift/blob/12b98a65169f36db675cc2332c471027a3564728/docs/ADRs/2026-09-23-framework-target-links-carthage-dependencies.md

> Carthage apps therefore shipped **two copies** of Contentful, AlamofireImage and Alamofire: Carthage's, and the one inside RichTextRenderer.

Where it could be seen that day: so the Xcode build of the framework target resolves its dependencies through
CocoaPods, and the generated `Pods` project and `.xcconfig` files are part of that
build's inputs.
