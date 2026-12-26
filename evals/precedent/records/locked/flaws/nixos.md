The plan added the second drive as a second set of folders in every media app. So each show or film could sit on either drive, depending on which folder was picked when it was fetched. The player also had to be told about both places. [cut: a passage]

The project's own words later: https://github.com/s1n7ax/nixos/blob/4a3666365ece040bec32c8a667ae9dd491f5f50b/doc/adr/0002-single-purpose-storage-drives.md

> Where a given show or movie lived depended on which root
>   folder was picked at grab time, and Jellyfin had to be told about both.

Where it could be seen that day: Plan: "The ARR apps can use both drives as root folders; the HDD absorbs overflow the
  SSD cannot hold." and its list "sonarr → `/tv-hdd`, `/downloads-hdd`", "jellyfin → `/movies-hdd`, `/tv-hdd`".
