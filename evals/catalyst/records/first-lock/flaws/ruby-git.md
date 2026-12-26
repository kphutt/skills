Part 3 of the rule turns a path holding '..' into text-only form before anything opens it. The operating system, and so git, follows a symlink first and only then applies '..', so a path through a linked folder can point at a different place than git would open for the same argument. The plan claimed the call does what the shell plus git would do.

The project's own words later: https://github.com/ruby-git/ruby-git/blob/9569733280b1dc6795add02192aaf8dac0083228/docs/adr/0012-a-dot-dot-directly-after-a-symlink-follows-the-link.md

> ADR-0010 said `File.expand_path` "does what the shell plus git would do". That was
> wrong for this case.

Where it could be seen that day: The `..` normalization is lexical, so a path through a symlinked directory resolves to where the link appears rather than where it points, and git never sees the intermediate directories. Outside fact: path resolution on Unix follows a symlink before applying '..' (POSIX pathname resolution, public for decades).

Public fact it needs: https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap04.html (POSIX.1-2017, section 4.13 Pathname Resolution, 2018 edition)
