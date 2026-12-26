The plan cured a restore failure caused by duplicated versions with a hand-made property file that covers only two package families. Every other package version stayed written in each project file that used it. The repository's samples already used NuGet central package management, which covers all packages.

The project's own words later: https://github.com/hsn-soft/base-framework/blob/0554b6f7dfd4e732472304432a69514016becf81/docs/adr/0134-package-versions-are-managed-centrally-and-a-library-awaits-with-configureawait-false.md

> the versions of every other package (91 references) were written in the project file that uses it, so a new patch of Npgsql, RabbitMQ.Client or Testcontainers was an edit in as many places as there are users. The samples already use central package management (`samples/Directory.Packages.props`).

Where it could be seen that day: samples/Directory.Packages.props at e12713cfa4e1fc694ab34ad763f4c42b21f12735 has `<ManagePackageVersionsCentrally>true</ManagePackageVersionsCentrally>`; plan sentence: **`common.versions.props` holds the versions**
