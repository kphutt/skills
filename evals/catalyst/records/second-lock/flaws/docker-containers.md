The plan treated the Docker Hub rate-limit failures as needing a new mirror. It noted that the existing GHCR override sometimes did not apply, but did not find out why. The build action checked a cache tag that did not exist for postgres, so it silently fell back to Docker Hub even when the cache was warm.

The project's own words later: https://github.com/oorabona/docker-containers/blob/62b86882140a1f5fd32efac33f20365e293abd81/docs/adr/ADR-009-dockerhub-pullthrough-mirror.md

> - **#492** fixed the root cause that was forcing builds into the docker.io
>   fallback (the GHCR cache check used `:latest` instead of the version tag,
>   so the override was silently dropped and builds went straight to docker.io
>   even when GHCR was warm).

Where it could be seen that day: .github/actions/build-container/action.yaml at 8d37b6c700e4aec36696e090c60a6b6ccbf6bf12: 'raw_tag=$(yq -r ".base_image_cache[$i].tags[0] // \"latest\"" "./$container/config.yaml")', while postgres/config.yaml has 'tags_from_versions: true' and no tags.
